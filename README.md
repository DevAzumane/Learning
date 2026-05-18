# FastAPI Learning Notes 🚀

---

# 1. FastAPI Basics

## What is FastAPI?

Modern Python backend framework for:
- APIs
- AI services
- ML serving
- OCR systems
- Microservices

Built using:
- Starlette → web layer
- Pydantic → validation

---

## Why FastAPI?

- Fast performance
- Async support
- Swagger docs
- Validation
- Type safety
- Great for AI backends

---

## Installation

```bash
pip install fastapi uvicorn
```

---

## Run Server

```bash
uvicorn app.main:app --reload
```

---

## Project Structure

```text
app/
├── main.py
├── routes/
├── models/
├── services/
├── middleware/
└── exceptions/
```

---

# 2. Core Concepts

---

## Route

```python
@app.get("/")
def home():
    return {"message": "Hello"}
```

---

## HTTP Methods

| Method | Purpose |
|---|---|
| GET | fetch |
| POST | create |
| PUT | update |
| DELETE | remove |

---

## Sync vs Async

### Sync

```python
def route():
```

CPU/simple tasks.

---

### Async

```python
async def route():
```

Used for:
- APIs
- DB calls
- uploads
- network I/O

---

# 3. Parameters

---

## Path Params

```python
@app.get("/square/{n}")
```

Example:

```text
/square/5
```

---

## Query Params

```python
@app.get("/search")
def search(query: str):
```

Example:

```text
/search?query=phone
```

---

# 4. Pydantic

---

## BaseModel

```python
class User(BaseModel):
    username: str
```

Purpose:
- validation
- serialization
- schema generation

---

## Field Validation

```python
text: str = Field(
    min_length=3
)
```

---

## Optional Fields

```python
from typing import Optional

phone: Optional[str] = None
```

---

## Nested Models

```python
class Address(BaseModel):
    city: str

class User(BaseModel):
    address: Address
```

---

## Validators

```python
@field_validator("username")
```

Used for:
- custom validation
- business rules

---

## Response Model

```python
@app.get(
    "/user",
    response_model=UserResponse
)
```

Purpose:
- clean API output
- hide sensitive fields

---

# 5. File Uploads

---

## UploadFile

```python
file: UploadFile = File(...)
```

Used for:
- OCR
- PDFs
- AI pipelines

---

## UploadFile vs bytes

| UploadFile | bytes |
|---|---|
| streamed | loads fully |
| scalable | memory heavy |

---

# 6. Middleware

---

## Purpose

Runs:
- before request
- after response

Used for:
- logging
- metrics
- auth
- tracing

---

## Middleware Example

```python
@app.middleware("http")
async def middleware(
    request,
    call_next
):
    response = await call_next(request)
    return response
```

---

# 7. Exception Handling

---

## HTTPException

```python
raise HTTPException(
    status_code=404,
    detail="Not found"
)
```

---

## Custom Exception Handler

```python
@app.exception_handler(
    MyException
)
```

Purpose:
- clean errors
- custom API responses

---

# 8. Swagger Docs

---

## URLs

```text
/docs
/redoc
/openapi.json
```

---

## Benefits

- API testing
- schema docs
- auth testing
- frontend integration

---

# 9. JWT Authentication

---

## JWT Flow

```text
Login
↓
Verify Password
↓
Generate JWT
↓
Client Stores Token
↓
Send Bearer Token
↓
Protected Access
```

---

## JWT Structure

```text
header.payload.signature
```

---

## JWT Contains

| Field | Purpose |
|---|---|
| sub | user |
| exp | expiry |
| role | permissions |

---

# 10. Password Hashing

---

## Why Hash Passwords?

Never store raw passwords.

---

## Flow

```text
password
↓
bcrypt hash
↓
stored hash
```

---

## Verification

```python
pwd_context.verify()
```

---

## Hash vs Encryption

| Hash | Encryption |
|---|---|
| one-way | reversible |
| passwords | data protection |

---

# 11. Bearer Token

---

## Header

```http
Authorization: Bearer <token>
```

---

## Purpose

Authentication proof.

---

## Bearer Flow

```text
JWT Generated
↓
Client Stores Token
↓
Token Sent In Requests
↓
Backend Verifies
```

---

# 12. OAuth2

---

## OAuth2PasswordBearer

Extracts token from:

```http
Authorization Header
```

---

## Example

```python
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login"
)
```

---

## Important

Only extracts token.
Does NOT validate JWT.

---

## OAuth2PasswordRequestForm

Used because OAuth2 login expects:

```text
application/x-www-form-urlencoded
```

NOT JSON.

---

# 13. Dependency Injection

---

## Depends()

```python
Depends()
```

Used for:
- auth
- DB sessions
- reusable logic

---

## Example

```python
token: str = Depends(
    oauth2_scheme
)
```

---

## Flow

```text
Request
↓
Dependency Resolves
↓
Route Receives Value
```

---

# 14. Protected Routes

---

## Example

```python
@app.get("/protected")
```

Requires:
- valid JWT
- bearer token

---

## Flow

```text
Authorization Header
↓
Extract Token
↓
Verify JWT
↓
Access Granted
```

---

# 15. Middleware vs Dependency

| Middleware | Dependency |
|---|---|
| global | route specific |
| logging/metrics | reusable logic |
| all routes | selected routes |

---

# 16. Background Tasks

---

## Purpose

Run long tasks:
- after response
- without blocking API

---

## Example

```python
background_tasks.add_task()
```

---

## Flow

```text
Upload File
↓
Return 202
↓
Background Processing
```

---

## Why Important?

Avoid:

```text
20 min waiting request
```

---

## HTTP 202

```text
Accepted for processing
```

---

# 17. Polling

---

## Problem

Background tasks take time.

Frontend needs status updates.

---

## Polling Flow

```text
Upload
↓
Receive Job ID
↓
Frontend Repeatedly Checks
↓
Completed
↓
Result Returned
```

---

## Why Polling?

Avoid:
- long open requests
- timeouts
- blocked connections

---

# 18. Polling vs WebSockets

| Polling | WebSocket |
|---|---|
| repeated requests | realtime connection |
| simpler | realtime updates |
| more network calls | persistent connection |

---

# 19. BackgroundTasks vs Celery

| BackgroundTasks | Celery |
|---|---|
| lightweight | distributed |
| same process | separate workers |
| small tasks | heavy workloads |
| no retries | retry support |

---

# 20. Production Architecture

```text
Client
↓
FastAPI API
↓
Queue (Redis/RabbitMQ)
↓
Celery Workers
↓
AI/OCR Processing
↓
Database
```

---

# 21. Key Backend Concepts Learned

- Routes
- Async APIs
- Validation
- JWT Auth
- OAuth2
- Middleware
- Dependency Injection
- File Uploads
- Swagger
- Background Tasks
- Polling
- Stateless Authentication
- API Scalability

---

# 22. Important Interview Points

---

## Why FastAPI is Fast?

- ASGI
- async architecture
- Starlette performance

---

## Why JWT?

- stateless auth
- scalable APIs

---

## Why Pydantic?

- validation
- schema generation
- type safety

---

## Why Background Tasks?

- non-blocking APIs
- async processing

---

## Why Polling?

- check async job completion
- avoid long-running HTTP requests