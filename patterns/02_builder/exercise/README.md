# Builder Exercise: HTTP Request Builder

Implement the same HTTP request builder in Python and C++17.

The exercise models a small API client. An HTTP request can contain a method, a
path, query parameters, headers, and an optional body. Constructing it directly
quickly becomes difficult to read:

```python
request = HttpRequest(
    "POST",
    "/v1/orders",
    {"dry_run": "true"},
    {"Accept": "application/json", "Content-Type": "application/json"},
    '{"item":"book","quantity":2}',
)
```

It is also easy for direct construction to produce an invalid request, such as one
without a method or path. Move the construction and validation into a Builder so
client code can describe the request one step at a time:

```python
request = (
    HttpRequestBuilder()
    .method("POST")
    .path("/v1/orders")
    .query_param("dry_run", "true")
    .header("Accept", "application/json")
    .header("Content-Type", "application/json")
    .body('{"item":"book","quantity":2}')
    .build()
)
```

The C++ client should offer the same readable sequence of operations.

## Desired Implementation

Create these pattern roles in both languages:

| Role | Required behavior |
| --- | --- |
| `HttpRequest` | An immutable value containing the method, path, query parameters, headers, and optional body. |
| `RequestBuilder` | The contract for the construction steps used by the Director. |
| `HttpRequestBuilder` | Stores the request under construction, supports fluent method chaining, validates it, and creates an independent `HttpRequest`. |
| `ApiRequestDirector` | Contains reusable recipes for common JSON API requests. It depends on `RequestBuilder`, not on `HttpRequestBuilder`. |
| Client | Chooses a builder and either uses it directly or passes it to the Director. |

Use equivalent public operations in Python and C++:

```text
reset()
method(value)
path(value)
query_param(name, value)
header(name, value)
body(value)
build() -> HttpRequest
```

Every configuration method, including `reset()`, must return the current builder so
calls can be chained.

`ApiRequestDirector` must provide these two recipes:

```text
make_json_get(builder, path)
make_json_post(builder, path, json_body)
```

- `make_json_get` resets the builder, sets method `GET`, sets the supplied path,
  and adds `Accept: application/json`.
- `make_json_post` resets the builder, sets method `POST`, sets the supplied path,
  adds both `Accept: application/json` and
  `Content-Type: application/json`, and sets the supplied body.
- Each recipe returns the request produced by `build()`.

The Director defines **which construction steps run**. The concrete builder defines
**how those steps are stored and turned into a product**. Keep request-specific
validation in the concrete builder rather than in the Director.

## Rules and Validation

Implement the following behavior consistently in both languages:

- `reset()` removes all accumulated state.
- A method is required. Store it in uppercase so `"post"` becomes `"POST"`.
- A path is required and must begin with `/`.
- Header and query parameter names must not be empty.
- Adding the same header or query parameter again replaces its previous value.
- A `GET` request must not contain a body.
- A built request is a snapshot. Later changes to the builder must not change a
  request that was already built.
- Calling `build()` does not implicitly reset the builder.

Reject an empty header or query parameter name immediately in `header()` or
`query_param()`. Validate the completed request in `build()`: reject a missing
method, a missing or malformed path, and a `GET` request with a body. This timing
keeps the fluent steps order-independent; for example, a client may set the body
before it sets the method.

Use `ValueError` for every validation failure in Python and
`std::invalid_argument` in C++.

Do not add networking or send the request. The completed `HttpRequest` value is the
product of this exercise.

## Shared Acceptance Examples

Both implementations must pass the same observable cases.

### 1. Build a request directly

Given:

```text
method: post
path: /v1/orders
query parameters: dry_run=true
headers:
  Accept=application/json
  X-Trace-Id=abc123
body: {"item":"book","quantity":2}
```

The built request must contain exactly:

```text
method == "POST"
path == "/v1/orders"
query parameters == {"dry_run": "true"}
headers == {
  "Accept": "application/json",
  "X-Trace-Id": "abc123"
}
body == '{"item":"book","quantity":2}'
```

### 2. Use both Director recipes

```text
make_json_get(builder, "/v1/books")
```

must create a bodyless `GET /v1/books` request whose only header is
`Accept=application/json`.

```text
make_json_post(builder, "/v1/books", '{"title":"Builder"}')
```

must create a `POST /v1/books` request with the supplied body and exactly the
`Accept` and `Content-Type` JSON headers described above.

### 3. Replace duplicate values

After calling `header("Accept", "text/plain")` and then
`header("Accept", "application/json")`, the product must contain one `Accept`
header with value `application/json`. Test the same behavior for a duplicate query
parameter.

### 4. Keep products independent

Build request A, change the builder, and build request B. Request A must retain its
original values.

### 5. Reject invalid requests

Test each of these errors through the public API:

- build without a method;
- build without a path;
- path does not begin with `/`;
- empty header or query parameter name; and
- a `GET` request has a body.

## Files to Create

```text
exercise/
├── README.md
├── python/
│   ├── your_solution.py
│   └── test_your_solution.py
└── cpp/
    ├── CMakeLists.txt
    ├── your_solution.hpp
    ├── your_solution.cpp
    └── test_your_solution.cpp
```

Create the language directories and implementation files when you begin. No
reference solution is provided.

## Python Requirements

- Add type annotations to all public operations.
- Represent `HttpRequest` as an immutable value, for example with a frozen data
  class. Ensure its header and query collections cannot be mutated indirectly.
- Define `RequestBuilder` deliberately with an abstract base class or `Protocol`.
- Tests must depend on public behavior rather than private builder fields.
- Run the tests from `exercise/python` with:

```bash
python -m pytest
```

## C++17 Requirements

- Declare the public contract in the header.
- Give `RequestBuilder` a virtual destructor and pure virtual construction
  operations.
- Use value semantics for `HttpRequest`; dynamic ownership is not required.
- Return `RequestBuilder&` from fluent interface operations.
- Mark accessors and other non-mutating operations `const`.
- Tests must depend on public behavior rather than private builder fields.
- Build and test from `exercise/cpp` with:

```bash
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

## Definition of Done

- Python and C++ expose equivalent behavior for the scenario above.
- Construction happens in a separate builder and finishes with `build()`.
- The Director works through the `RequestBuilder` contract.
- Both direct fluent construction and the two reusable recipes are tested.
- All validation and snapshot cases are covered.
- The client never needs to call the long `HttpRequest` constructor shown in the
  introduction.

## Reflection

After both versions pass, consider:

1. When is the Director more useful than calling the fluent builder directly?
2. Why must `build()` copy the builder's mutable collections?
3. Which interface requirements are explicit in C++ but optional in Python?
4. How would you add an `authorization_bearer(token)` construction step without
   changing existing client code?
