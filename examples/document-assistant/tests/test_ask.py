"""RAG endpoint: answers with citations, refusals, history (FakeEmbedder + FakeLLM)."""
import pytest

from app.rag.answer import build_prompt, is_refusal
from app.rag.llm import REFUSAL


@pytest.fixture
def indexed(client, collection):
    for title, content in {
        "Vacation and Leave": "Employees receive 26 days of paid vacation per year.",
        "Expense Reimbursement": "Receipts are required for expenses above 25 EUR.",
    }.items():
        client.post("/api/documents", json={"collection_id": collection["id"], "title": title, "content": content})
    assert client.post("/api/index").status_code == 200


def test_answer_with_citation_is_stored(client, indexed):
    r = client.post("/api/ask", json={"question": "How many vacation days do employees receive?"})
    assert r.status_code == 201
    body = r.json()
    assert r.headers["location"] == f"/api/questions/{body['id']}"
    assert body["refused"] is False
    assert "26 days" in body["answer"] and "[1]" in body["answer"]
    cited = [s for s in body["sources"] if s["cited"]]
    assert len(cited) == 1 and cited[0]["title"] == "Vacation and Leave"
    # the same answer can be read back from the history
    again = client.get(f"/api/questions/{body['id']}").json()
    assert again["answer"] == body["answer"] and len(again["sources"]) == len(body["sources"])


def test_refusal_when_documents_do_not_contain_the_answer(client, indexed):
    body = client.post("/api/ask", json={"question": "Who won the football world cup?"}).json()
    assert body["refused"] is True
    assert body["answer"] == REFUSAL
    assert not any(s["cited"] for s in body["sources"])


def test_refusal_without_calling_the_model_when_nothing_is_indexed(client, collection):
    body = client.post("/api/ask", json={"question": "How many vacation days?"}).json()
    assert body["refused"] is True and body["sources"] == []


def test_history_lists_latest_first_with_cited_count(client, indexed):
    client.post("/api/ask", json={"question": "How many vacation days do employees receive?"})
    client.post("/api/ask", json={"question": "Who won the football world cup?"})
    items = client.get("/api/questions").json()
    assert [i["question"] for i in items][:2] == ["Who won the football world cup?",
                                                  "How many vacation days do employees receive?"]
    assert items[0]["cited_sources"] == 0 and items[1]["cited_sources"] == 1


def test_delete_question_and_404s(client, indexed):
    qid = client.post("/api/ask", json={"question": "Receipts above which amount?"}).json()["id"]
    assert client.delete(f"/api/questions/{qid}").status_code == 204
    assert client.get(f"/api/questions/{qid}").status_code == 404
    assert client.delete(f"/api/questions/{qid}").status_code == 404


def test_ask_validation(client, collection):
    assert client.post("/api/ask", json={"question": "  "}).status_code == 400
    assert client.post("/api/ask", json={"question": "abc", "k": 50}).status_code == 400
    assert client.post("/api/ask", json={"question": "abc", "temperature": 1}).status_code == 400
    r = client.post("/api/ask", json={"question": "abc def", "collection_id": 999})
    assert r.status_code == 400 and r.json()["error"]["details"][0]["field"] == "collection_id"


def test_invented_citation_numbers_are_ignored(client, indexed):
    class Liar:
        name = "fake/liar"
        def generate(self, system, prompt):
            return "Employees get 26 days [1]. Also see [9]."
    client.app.state.llm = Liar()
    body = client.post("/api/ask", json={"question": "vacation days?"}).json()
    assert [s["rank"] for s in body["sources"] if s["cited"]] == [1]


def test_prompt_numbers_passages_and_detects_refusals():
    prompt = build_prompt("Q?", [{"title": "A", "content": "x"}, {"title": "B", "content": "y"}])
    assert "[1] A\nx" in prompt and "[2] B\ny" in prompt and prompt.endswith("Question: Q?")
    assert is_refusal("I don't know based on the documents.") and not is_refusal("Yes [1].")


def test_gemini_falls_back_to_the_next_model_on_quota_errors(monkeypatch):
    import httpx
    import pytest
    from app.rag.llm import GeminiLLM, ModelError

    calls = []

    def fake_post(url, **kw):
        model = url.split("/models/")[1].split(":")[0]
        calls.append(model)
        req = httpx.Request("POST", url)
        if model == "first":
            return httpx.Response(429, json={"error": {"message": "quota"}}, request=req)
        return httpx.Response(200, request=req, json={"candidates": [{"content": {"parts": [{"text": "26 days [1]."}]}}]})

    monkeypatch.setattr(httpx, "post", fake_post)
    llm = GeminiLLM(api_key="test", model="first,second")
    assert llm.generate("s", "p") == "26 days [1]."
    assert calls == ["first", "second"] and llm.last_model == "gemini/second"

    monkeypatch.setattr(httpx, "post", lambda url, **kw: httpx.Response(503, request=httpx.Request("POST", url)))
    with pytest.raises(ModelError, match="quota is busy"):
        GeminiLLM(api_key="test", model="a,b").generate("s", "p")
