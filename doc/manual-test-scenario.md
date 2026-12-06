# Manual test scenario — Document Assistant API (CRUD part)

This scenario complements the automated tests in
[`examples/document-assistant/tests/`](../examples/document-assistant/tests/). It checks the API exactly as a
client sees it: real HTTP requests against a running server and a real PostgreSQL database.

**Preparation**

```bash
cd examples/document-assistant
python -m scripts.init_db --reset --seed      # fresh database with the test data
uvicorn app.main:app --port 8000              # start the API
```

Then run the steps below in a second terminal, in this order (step 5 uses the id created in step 4).
The responses shown are the **actual output** recorded on 6 December 2026 (macOS, PostgreSQL 16.2,
pgvector 0.6.2). Timestamps and ids will differ on another machine.

| # | Step | Expected | Result |
|---|---|---|---|
| 1 | List collections | 200 | 200 ✅ |
| 2 | List the documents of collection 1, first page of 2 | 200 | 200 ✅ |
| 3 | Keyword search | 200 | 200 ✅ |
| 4 | Create a document | 201 | 201 ✅ |
| 5 | Read it back | 200 | 200 ✅ |
| 6 | Change one field (PATCH) | 200 | 200 ✅ |
| 7 | Invalid input: empty title, unknown field | 400 | 400 ✅ |
| 8 | Reference to a collection that does not exist | 400 | 400 ✅ |
| 9 | Duplicate title in the same collection | 409 | 409 ✅ |
| 10 | Delete a collection that still has documents | 409 | 409 ✅ |
| 11 | Delete the document | 204 | 204 ✅ |
| 12 | The document is gone | 404 | 404 ✅ |
| 13 | Statistics per collection | 200 | 200 ✅ |

All 13 steps behaved as specified in the API contract.

---

### 1. List collections

Expected: **200** · Actual: **200** ✅

```bash
curl -i -X GET http://localhost:8000/api/collections
```

```text
HTTP/1.1 200 OK

[
  {
    "id": 2,
    "name": "Database Notes",
    "description": "Our study notes on relational databases, indexes and vector search.",
    "document_count": 3,
    "created_at": "2026-12-06T16:51:42.017902+01:00"
  },
  {
    "id": 1,
    "name": "Lumen Labs Handbook",
    "description": "Employee handbook of Lumen Labs, a fictional software company used as demo data.",
    "document_count": 5,
    "created_at": "2026-12-06T16:51:42.017902+01:00"
  }
]
```

### 2. List the documents of collection 1, first page of 2

Expected: **200** · Actual: **200** ✅

```bash
curl -i -X GET http://localhost:8000/api/documents?collection_id=1&limit=2
```

```text
HTTP/1.1 200 OK

{
  "items": [
    {
      "id": 5,
      "collection_id": 1,
      "collection_name": "Lumen Labs Handbook",
      "title": "Onboarding Checklist",
      "source": "handbook/onboarding.md",
      "chars": 797,
      "created_at": "2026-12-06T16:51:42.017902+01:00",
      "updated_at": "2026-12-06T16:51:42.017902+01:00"
    },
    {
      "id": 4,
      "collection_id": 1,
      "collection_name": "Lumen Labs Handbook",
      "title": "Information Security Basics",
      "source": "handbook/security.md",
      "chars": 809,
      "created_at": "2026-12-06T16:51:42.017902+01:00",
      "updated_at": "2026-12-06T16:51:42.017902+01:00"
    }
  ],
  "total": 5,
  "limit": 2,
  "offset": 0
}
```

### 3. Keyword search

Expected: **200** · Actual: **200** ✅

```bash
curl -i -X GET http://localhost:8000/api/documents?q=phishing
```

```text
HTTP/1.1 200 OK

{
  "items": [
    {
      "id": 4,
      "collection_id": 1,
      "collection_name": "Lumen Labs Handbook",
      "title": "Information Security Basics",
      "source": "handbook/security.md",
      "chars": 809,
      "created_at": "2026-12-06T16:51:42.017902+01:00",
      "updated_at": "2026-12-06T16:51:42.017902+01:00"
    }
  ],
  "total": 1,
  "limit": 20,
  "offset": 0
}
```

### 4. Create a document

Expected: **201** · Actual: **201** ✅

```bash
curl -i -X POST http://localhost:8000/api/documents \
  -H 'Content-Type: application/json' \
  -d '{"collection_id": 1, "title": "Parking Rules", "source": "handbook/parking.md", "content": "Employees can book one of 12 parking places in the office garage through Harbor, at most two days per week."}'
```

```text
HTTP/1.1 201 Created
location: /api/documents/9

{
  "id": 9,
  "collection_id": 1,
  "collection_name": "Lumen Labs Handbook",
  "title": "Parking Rules",
  "source": "handbook/parking.md",
  "chars": 107,
  "created_at": "2026-12-06T16:51:42.111077+01:00",
  "updated_at": "2026-12-06T16:51:42.111077+01:00",
  "content": "Employees can book one of 12 parking places in the office garage through Harbor, at most two days per week."
}
```

### 5. Read it back

Expected: **200** · Actual: **200** ✅

```bash
curl -i -X GET http://localhost:8000/api/documents/9
```

```text
HTTP/1.1 200 OK

{
  "id": 9,
  "collection_id": 1,
  "collection_name": "Lumen Labs Handbook",
  "title": "Parking Rules",
  "source": "handbook/parking.md",
  "chars": 107,
  "created_at": "2026-12-06T16:51:42.111077+01:00",
  "updated_at": "2026-12-06T16:51:42.111077+01:00",
  "content": "Employees can book one of 12 parking places in the office garage through Harbor, at most two days per week."
}
```

### 6. Change one field (PATCH)

Expected: **200** · Actual: **200** ✅

```bash
curl -i -X PATCH http://localhost:8000/api/documents/9 \
  -H 'Content-Type: application/json' \
  -d '{"content": "Employees can book one of 15 parking places in the office garage through Harbor, at most two days per week."}'
```

```text
HTTP/1.1 200 OK

{
  "id": 9,
  "collection_id": 1,
  "collection_name": "Lumen Labs Handbook",
  "title": "Parking Rules",
  "source": "handbook/parking.md",
  "chars": 107,
  "created_at": "2026-12-06T16:51:42.111077+01:00",
  "updated_at": "2026-12-06T16:51:42.132097+01:00",
  "content": "Employees can book one of 15 parking places in the office garage through Harbor, at most two days per week."
}
```

### 7. Invalid input: empty title, unknown field

Expected: **400** · Actual: **400** ✅

```bash
curl -i -X POST http://localhost:8000/api/documents \
  -H 'Content-Type: application/json' \
  -d '{"collection_id": 1, "title": "", "content": "x", "author": "me"}'
```

```text
HTTP/1.1 400 Bad Request

{
  "error": {
    "status": 400,
    "code": "validation_error",
    "message": "The request contains invalid data.",
    "details": [
      {
        "field": "title",
        "problem": "String should have at least 1 character"
      },
      {
        "field": "author",
        "problem": "Extra inputs are not permitted"
      }
    ]
  }
}
```

### 8. Reference to a collection that does not exist

Expected: **400** · Actual: **400** ✅

```bash
curl -i -X POST http://localhost:8000/api/documents \
  -H 'Content-Type: application/json' \
  -d '{"collection_id": 99, "title": "t", "content": "c"}'
```

```text
HTTP/1.1 400 Bad Request

{
  "error": {
    "status": 400,
    "code": "validation_error",
    "message": "collection_id 99 does not exist.",
    "details": [
      {
        "field": "collection_id",
        "problem": "unknown collection"
      }
    ]
  }
}
```

### 9. Duplicate title in the same collection

Expected: **409** · Actual: **409** ✅

```bash
curl -i -X POST http://localhost:8000/api/documents \
  -H 'Content-Type: application/json' \
  -d '{"collection_id": 1, "title": "Parking Rules", "content": "again"}'
```

```text
HTTP/1.1 409 Conflict

{
  "error": {
    "status": 409,
    "code": "conflict",
    "message": "This collection already has a document titled 'Parking Rules'.",
    "details": []
  }
}
```

### 10. Delete a collection that still has documents

Expected: **409** · Actual: **409** ✅

```bash
curl -i -X DELETE http://localhost:8000/api/collections/2
```

```text
HTTP/1.1 409 Conflict

{
  "error": {
    "status": 409,
    "code": "conflict",
    "message": "Collection 2 still contains 3 document(s). Delete them first.",
    "details": []
  }
}
```

### 11. Delete the document

Expected: **204** · Actual: **204** ✅

```bash
curl -i -X DELETE http://localhost:8000/api/documents/9
```

```text
HTTP/1.1 204 No Content

```

### 12. The document is gone

Expected: **404** · Actual: **404** ✅

```bash
curl -i -X GET http://localhost:8000/api/documents/9
```

```text
HTTP/1.1 404 Not Found

{
  "error": {
    "status": 404,
    "code": "not_found",
    "message": "Document 9 does not exist.",
    "details": []
  }
}
```

### 13. Statistics per collection

Expected: **200** · Actual: **200** ✅

```bash
curl -i -X GET http://localhost:8000/api/stats
```

```text
HTTP/1.1 200 OK

{
  "collections": [
    {
      "id": 2,
      "name": "Database Notes",
      "documents": 3,
      "chars": 3070,
      "chunks": 0,
      "embedded_chunks": 0,
      "last_update": "2026-12-06T16:51:42.017902+01:00"
    },
    {
      "id": 1,
      "name": "Lumen Labs Handbook",
      "documents": 5,
      "chars": 4417,
      "chunks": 0,
      "embedded_chunks": 0,
      "last_update": "2026-12-06T16:51:42.017902+01:00"
    }
  ]
}
```


## Also check in the browser

Open <http://localhost:8000/docs>. FastAPI generates interactive documentation from the code: every endpoint,
its parameters, the request and response models and the possible status codes can be tried with
**Try it out**.


## Browser test on the live demo (Salih, 2026-12-06)

I tested every screen of the live demo in my browser.

- The first time I opened the site it took around a minute to load. This is normal for the free hosting. After that everything was quick, answers came back in about one second.
- I asked three questions that the handbook can answer (hotel limit in Warsaw, which day I must be in the office, paid days for volunteering). All three answers were correct and had a source number. When I clicked the number, I saw the exact passage.
- I also asked two questions that are not in the documents ("what is the ceo of nvdia", "what is the company stock price"). The assistant said "I don't know based on the documents." both times and did not make anything up. This is the behaviour we explain in chapter 1.
- In Documents I added a test document, changed it and deleted it. All worked. When I left the title empty, I got an error message, so validation works.
- In Search lab I compared the three search methods with my own question. Vector and hybrid search found the right document.
- History showed all the questions I asked.
- One interesting thing: for the hotel question the answer said "Since Warsaw is a capital city". This is true, but the document never mentions Warsaw. So the model did a small reasoning step by itself. Good to keep in mind when we say "answers only from the documents".
