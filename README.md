# Unified Order Tracking API

## Project Overview

The **Unified Order Tracking API** is a centralized REST API developed using Python and FastAPI to manage customer orders and track shipments across multiple courier services.

The application provides APIs for order creation, retrieval, listing, cancellation, and shipment tracking. It follows REST API principles, uses Pydantic for request validation, and separates business logic from API endpoints through a repository-based architecture.

This project is developed incrementally through multiple milestones, with each milestone introducing new functionality and concepts.

## Technology Stack

- **Programming Language:** Python
- **Backend Framework:** FastAPI
- **Data Validation:** Pydantic
- **ASGI Server:** Uvicorn
- **API Documentation:** Swagger UI / OpenAPI
- **Version Control:** Git and GitHub
- **Storage:** In-memory repository (initial implementation)

---

## Project Structure

```text
order-tracking-api-deepanwitha/
│
├── src/
│   └── tracking_api/
│       ├── __init__.py
│       ├── main.py
│       ├── models.py
│       └── repository.py
│
├── fake_couriers/
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements-dev.txt
└── README.md
```

*The project structure will expand as additional milestones are implemented.*

---

# Development Milestones

## Milestone 1 – Minimal FastAPI Service

### Objective
Set up the initial FastAPI application and establish a working API service.

### Implementation
- Initialized the FastAPI application.
- Configured the application title, description, and version.
- Implemented a health-check endpoint.
- Started the application using Uvicorn.
- Explored automatic API documentation using Swagger UI and OpenAPI.

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks API service availability |

### Sample Response

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

### Concepts Covered
- FastAPI application initialization
- API routing
- HTTP methods
- Uvicorn and ASGI
- Health-check endpoints
- Swagger UI
- OpenAPI documentation

---

## Milestone 2 – Pydantic Models and Request Validation

### Objective
Implement structured request validation using Pydantic models to ensure that incoming order data satisfies the required field constraints and business rules.

### Implementation
- Created reusable Pydantic models for order data.
- Implemented customer detail validation.
- Added delivery address validation.
- Implemented order item validation.
- Validated phone numbers and PIN codes.
- Added payment mode validation using Literal types.
- Implemented order total calculation using Decimal.
- Added conditional validation for COD and PREPAID payments.

### Models Implemented

| Model | Responsibility |
|---|---|
| `Address` | Validates delivery address details |
| `OrderItem` | Validates product SKU, quantity, and unit price |
| `OrderCreate` | Validates the complete order request |

### Validation Rules

**Customer details**
- Customer name must contain at least 2 characters.
- Maximum customer name length is 60 characters.
- Phone number must be a valid 10-digit Indian mobile number.

**Address**
- Address line must contain at least 3 characters.
- Maximum address line length is 120 characters.
- PIN code must follow the six-digit Indian PIN code format.

**Order items**
- At least one item is required.
- Quantity must be greater than zero and cannot exceed 20.
- Unit price must be greater than zero.
- Unit price supports up to two decimal places.

**Payment validation**
- Supported payment modes: `COD` and `PREPAID`.
- COD requires a COD amount.
- COD amount must match the calculated order total.
- PREPAID orders must not include a COD amount.

### Concepts Covered
- Pydantic BaseModel
- Field validation using `Field()`
- Literal types
- Decimal arithmetic
- Model validators
- Computed properties
- Request body validation
- HTTP 422 validation errors

---

## Milestone 3 – Order Management Endpoints

### Objective
Implement order creation, retrieval, listing, and cancellation using an in-memory repository while following REST API conventions.

### Implementation

**1. Create Order**

`POST /v1/orders`

- Accepts validated order details.
- Generates a unique order ID.
- Calculates the order total.
- Stores the order in the in-memory repository.
- Returns HTTP 201 Created.
- Includes a Location response header pointing to the newly created order.

**2. Retrieve Order by ID**

`GET /v1/orders/{order_id}`

- Retrieves an order using its unique order ID.
- Returns HTTP 200 OK when the order exists.
- Returns HTTP 404 Not Found when the order does not exist.

**3. List Orders**

`GET /v1/orders`

- Retrieves all stored orders.
- Supports filtering by order status.
- Supports pagination using `limit` and `offset`.
- Returns the total number of matching orders through the `X-Total-Count` response header.

Example:

`GET /v1/orders?status=CREATED&limit=10&offset=0`

**4. Cancel Order**

`DELETE /v1/orders/{order_id}`

- Cancels an existing order.
- Updates the order status to `CANCELLED`.
- Returns HTTP 204 No Content on successful cancellation.
- Returns HTTP 404 Not Found when the order does not exist.
- Returns HTTP 409 Conflict when the shipment is in transit.

### Models and Components

| Component | Responsibility |
|---|---|
| `OrderResponse` | Defines the public order response |
| `OrderRepository` | Manages in-memory order storage and operations |

### Repository Methods

| Method | Responsibility |
|---|---|
| `create()` | Generates an order ID and stores the order |
| `get()` | Retrieves an order by ID |
| `list()` | Returns all stored orders |
| `cancel()` | Updates an order's status to CANCELLED |

### Response Model

The `OrderResponse` model controls which fields are exposed to API clients:

- `order_id`
- `status`
- `total`

Internal repository fields are excluded from API responses.

### HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 | Successful retrieval |
| 201 | Order created successfully |
| 204 | Order cancelled successfully |
| 404 | Order not found |
| 409 | Conflict – shipment is in transit |
| 422 | Request validation failed |

### Concepts Covered
- Repository pattern
- In-memory data storage
- REST API conventions
- POST, GET, and DELETE methods
- Path parameters
- Query parameters
- Filtering and pagination
- Response models
- HTTPException
- HTTP status codes
- Response headers
- Idempotent operations

### Current Storage Limitation

Orders are currently stored in an in-memory Python dictionary. Therefore, all stored orders are lost when the application restarts. Persistent database storage can be introduced in a subsequent milestone.


## M4 — Settings, Dependency Injection and API Key Security

### Overview

M4 introduces centralized application configuration, dependency injection, and API key authentication to the Unified Order Tracking API.

The goal is to protect order-management endpoints and separate application configuration and shared dependencies from endpoint logic.

### Features Implemented

#### 1. Environment-Based Configuration

Implemented application settings using `pydantic-settings`.

The application reads the following configuration values from environment variables:

| Variable | Description | Example |
|---|---|---|
| `API_KEYS` | List of valid API keys | `["key-123"]` |
| `COURIER_TIMEOUT_SECONDS` | Courier request timeout in seconds | `5` |
| `WEBHOOK_SECRET` | Secret reserved for webhook signature validation | `dev-webhook-secret` |

Configuration is maintained in:

- `src/tracking_api/config.py`
- `.env.example`

Actual credentials and secrets are stored locally in `.env`, which must not be committed to Git.

#### 2. Dependency Injection

Implemented FastAPI dependencies in `src/tracking_api/deps.py`.

**Repository dependency**

The `get_repository()` function provides access to the shared `OrderRepository` instance.

**API key dependency**

The `verify_api_key()` function validates the API key supplied through the `X-API-Key` request header.

This keeps authentication logic separate from individual endpoint implementations.

#### 3. API Key Authentication

All `/v1` order-management endpoints require a valid `X-API-Key` header.

| Endpoint | Authentication |
|---|---|
| `POST /v1/orders` | Required |
| `GET /v1/orders` | Required |
| `GET /v1/orders/{order_id}` | Required |
| `DELETE /v1/orders/{order_id}` | Required |
| `GET /health` | Not required |

Missing or invalid API keys return `401 Unauthorized`.

### Configuration Example

Local `.env` file:

```env
API_KEYS=["key-123"]
COURIER_TIMEOUT_SECONDS=5
WEBHOOK_SECRET=dev-webhook-secret
```

The committed `.env.example` contains placeholder values only.

### Dependencies Added

- `pydantic-settings` — reads and validates environment-based application settings.
- `python-dotenv` — enables loading configuration from the `.env` file.

### Manual Verification

The following authentication scenarios were checked:

| Scenario | Expected HTTP Status |
|---|---:|
| Request without API key | 401 Unauthorized |
| Request with an incorrect API key | 401 Unauthorized |
| Request with a valid API key | 200 OK |

The valid-key request to `GET /v1/orders` returns the order list.

### Concepts Learned

- Environment variables and application configuration
- Pydantic Settings
- FastAPI dependency injection using `Depends`
- Request header validation using `Header`
- API key authentication
- HTTP 401 Unauthorized
- Separation of concerns
- Keeping secrets outside version control

### M4 Outcome

The API now uses centralized configuration and reusable dependencies. All order-management endpoints are protected by API key authentication, while the health-check endpoint remains publicly accessible.


## M5 – Centralized Error Handling

### Objective
Implement a consistent error response format across the API, including domain errors, request validation errors, HTTP exceptions, and unexpected server errors.

### Implementation

- Created custom domain exceptions:
  - `OrderNotFound` – raised when an order does not exist.
  - `InvalidOrderState` – raised when an operation is not allowed for the current order state.
- Updated `OrderRepository` to raise domain exceptions instead of returning failure flags.
- Created centralized exception handlers in `handlers.py`.
- Registered exception handlers in `main.py`.
- Added request ID middleware to generate a unique ID for every incoming request.
- Added standardized JSON responses for HTTP and validation errors.
- Added server-side logging for unexpected exceptions without exposing internal error details to API clients.

### Standard Error Response

```json
{
  "error": {
    "code": "ORDER_NOT_FOUND",
    "message": "Order ORD-9999 not found",
    "request_id": "req-..."
  }
}
```

### Error Handling

| HTTP Status | Error Code | Description |
|---|---|---|
| 401 | UNAUTHORIZED | Missing or invalid API key |
| 404 | ORDER_NOT_FOUND | Requested order does not exist |
| 409 | INVALID_ORDER_STATE | Operation conflicts with the order's current state |
| 422 | VALIDATION_ERROR | Request data failed validation |
| 500 | INTERNAL | Unexpected server-side error |

### Files Added or Updated

- `src/tracking_api/errors.py`
- `src/tracking_api/handlers.py`
- `src/tracking_api/repository.py`
- `src/tracking_api/main.py`

### Industry Practice Learned

Centralized exception handling creates predictable API contracts, improves debugging through request IDs, and prevents internal server details from being exposed to clients.

### Verification

- API server startup checked.
- Manual error-response checks were performed for selected error scenarios.
- Unexpected server error testing was skipped.

## M6 – Async Courier Fan-Out

### Objective
Fetch tracking information from multiple courier partners concurrently using asynchronous HTTP requests.

### Implementation
- Added `httpx` for asynchronous HTTP communication.
- Created a shared `httpx.AsyncClient` using FastAPI lifespan.
- Configured a 2-second timeout for courier requests.
- Added `asyncio.Semaphore` to control concurrent courier requests.
- Used `asyncio.gather()` with `return_exceptions=True` to fetch courier responses concurrently.
- Added support for partial results when one or more courier requests fail.
- Added `X-Partial-Result: true` response header when courier results are incomplete.
- Added `GET /v1/orders/{order_id}/tracking`.

### Courier Partners
- SwiftKart
- BluePost
- DashLine

### Files Added/Updated
- `src/tracking_api/courier_client.py`
- `src/tracking_api/main.py`
- `requirements-dev.txt`

### Industry Practices
- Asynchronous I/O
- Shared HTTP client lifecycle management
- Request timeouts
- Concurrency control
- Graceful degradation and partial responses

### Verification
- Confirmed the FastAPI application starts with the shared HTTP client lifespan.
- Confirmed the tracking endpoint is registered in Swagger.
- Courier response verification is pending implementation of the fake courier server in M7.


### M7 — Fake Courier Server and the Blocking Trap

**Objective:** Simulate courier partner APIs and compare synchronous, threaded, and native asynchronous HTTP calls to understand how blocking operations affect FastAPI's event loop.

#### Implementation

- Created a fake FastAPI courier server in `fake_couriers/app.py`.
- Simulated three courier partners:
  - SwiftKart
  - BluePost
  - DashLine
- Added configurable courier response delay using `COURIER_DELAY_SECONDS`.
- Added configurable failure probability using `COURIER_FAILURE_RATE`.
- Created `fake_couriers/blocking_demo.py` with three approaches:
  - `/demo/sync` — synchronous `requests` calls inside an asynchronous route.
  - `/demo/thread` — synchronous calls moved to `asyncio.to_thread`.
  - `/demo/async` — concurrent requests using `httpx.AsyncClient`.
- Created `fake_couriers/benchmark.py` to send 20 concurrent tracking requests and measure `/health` endpoint latency.

#### Benchmark Results

The following are the observed local benchmark results:

| Approach | Health endpoint p95 | Successful requests |
|---|---:|---:|
| Synchronous `requests` | 13,250.67 ms | 20/20 |
| `asyncio.to_thread` | 50.30 ms | 20/20 |
| Native `httpx.AsyncClient` | 10,015.65 ms | 19/20 |

**Observation:** Moving synchronous calls to a worker thread significantly improved health endpoint responsiveness. The native async benchmark produced an unexpectedly high latency in this run, despite the individual async endpoint working successfully. This result should be treated as an unresolved benchmark limitation rather than evidence that native async HTTP is inherently slower.

#### Key Learning

- Blocking operations inside `async def` can block the event loop.
- `asyncio.to_thread` can move blocking I/O to a worker thread.
- `httpx.AsyncClient` supports non-blocking asynchronous HTTP requests.
- Benchmark results depend on server configuration, concurrency, and machine resources.

#### Files Added

- `fake_couriers/app.py`
- `fake_couriers/blocking_demo.py`
- `fake_couriers/benchmark.py`

#### Dependencies

- `fastapi`
- `uvicorn`
- `requests`
- `httpx`


## M10 – Request IDs, Logging and Containerization

### 1. Request ID Middleware

Implemented custom request context middleware to improve request tracing.

Features:
- Reads the `X-Request-ID` header from incoming requests.
- Generates a unique request ID when the client does not provide one.
- Uses Python `contextvars` to maintain request-specific context.
- Adds the request ID to application log records.
- Returns the request ID in the `X-Request-ID` response header.
- Measures request processing time.

### 2. Response Headers

Every response includes:

| Header | Description |
|---|---|
| `X-Request-ID` | Unique identifier for tracing a request |
| `X-Process-Time-ms` | Request processing time in milliseconds |

Example:

```http
X-Request-ID: req-a358ee93
X-Process-Time-ms: 2.15
```

### 3. Error Response Tracking

Request IDs are also included in error response bodies.

Example:

```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid or missing API key",
    "request_id": "error-test-123"
  }
}
```

### 4. Health and Readiness Endpoints

| Endpoint | Description |
|---|---|
| `GET /health` | Checks whether the API service is running |
| `GET /ready` | Checks whether the application is ready to serve requests |

Test using:

```powershell
curl.exe -i http://127.0.0.1:8000/health
curl.exe -i http://127.0.0.1:8000/ready
```

### 5. Docker Containerization

Created a Dockerfile to containerize the FastAPI application.

Docker implementation:
- Uses the official Python 3.12 slim image.
- Installs application dependencies.
- Copies the application source code.
- Runs the application using Uvicorn.
- Uses a non-root `appuser` for improved container security.
- Exposes port `8000`.

#### Build Docker Image

```powershell
docker build -t order-tracking-api .
```

#### Run Docker Container

```powershell
docker run --rm -p 8000:8000 --env-file .env order-tracking-api
```

#### Test Container Health

```powershell
curl.exe -i http://127.0.0.1:8000/health
```

#### Test Container Readiness

```powershell
curl.exe -i http://127.0.0.1:8000/ready
```

### 6. Docker Ignore Configuration

Added `.dockerignore` to exclude unnecessary files and sensitive configuration from the Docker build context.

Excluded:
- Virtual environments
- Python cache files
- Test cache directories
- Git metadata
- `.env` files
- IDE configuration files

### 7. M10 Verification

Successfully verified:

- Custom request ID propagation.
- Automatic request ID generation.
- Request ID in error response bodies.
- Request processing time response header.
- Request ID logging.
- `/health` endpoint.
- `/ready` endpoint.
- Successful Docker image build.
- Successful Docker container startup.
- HTTP 200 response from `/health` running inside Docker.
- Non-root Docker execution configured through `USER appuser`.
