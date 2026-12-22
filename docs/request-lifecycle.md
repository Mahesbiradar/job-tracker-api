# Django Request/Response Lifecycle

## Overview

Django follows the Model-View-Template (MVT) architectural pattern. When a client sends an HTTP request, Django processes it through several components before returning an HTTP response.

## Request/Response Flow

```text
Client
  |
  | HTTP Request
  v
Web Server (WSGI / ASGI)
  |
  v
Django Application
  |
  v
HttpRequest Object Created
  |
  v
Request Middleware
  |
  v
URL Dispatcher (ROOT_URLCONF)
  |
  | URL pattern matching
  v
View Function
  |
  |-- Interacts with Model (if required)
  |       |
  |       v
  |    Database
  |       |
  |       v
  |    Query Result
  |
  v
HttpResponse / JsonResponse
  |
  v
Response Middleware
  |
  v
Web Server
  |
  v
Client Receives HTTP Response
```

## Step-by-Step Explanation

1. **Client:** Sends an HTTP request to the Django application.

2. **Web Server (WSGI/ASGI):** Receives the request and communicates with the Django application through the appropriate interface.

3. **HttpRequest:** Django creates an HttpRequest object representing the incoming request.

4. **Request Middleware:** Middleware processes the request before it reaches the view. Examples include security, session and authentication middleware.

5. **URL Dispatcher:** Django checks the URL configuration specified by `ROOT_URLCONF` and matches the requested URL to a view.

6. **View:** The matched view handles the request and executes the required application logic.

7. **Model and Database:** If database operations are required, the view interacts with Django models through the ORM.

8. **HTTP Response:** The view returns an HttpResponse or a suitable subclass such as JsonResponse.

9. **Response Middleware:** Response middleware executes in reverse order compared with request middleware. Middleware can also return a response early, preventing subsequent middleware and the view from executing.

10. **Client:** The web server sends the final HTTP response to the client.

## Important Django Components

| Component | Responsibility |
|---|---|
| `settings.py` | Project configuration |
| `urls.py` | URL routing |
| `views.py` | Request handling and response generation |
| `models.py` | Data structure and database interaction |
| `middleware.py` | Request and response processing |
| `wsgi.py` | WSGI application entry point |
| `asgi.py` | ASGI application entry point |

## Example from Job Application Tracker

When a client requests:

```http
GET /api/v1/health/
```

The request reaches Django, passes through middleware, and is matched to the health-check view.

The view returns a JSON response:

```json
{
    "status": "ok"
}
```

The response passes through response middleware and is sent back to the client with HTTP 200 OK.

## Key Takeaways

- Django uses the MVT architectural pattern.
- The URL dispatcher maps incoming URLs to views.
- Middleware processes requests and responses.
- Views handle application logic and return HTTP responses.
- Models interact with the database through Django ORM.
- WSGI and ASGI provide interfaces between web servers and Django applications.