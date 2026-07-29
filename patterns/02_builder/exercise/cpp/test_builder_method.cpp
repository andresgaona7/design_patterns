#include <iostream>
#include <stdexcept>
#include <string>

#include "builder_method.cpp"

namespace
{
    void require(bool condition, const std::string &message)
    {
        if (!condition)
        {
            throw std::runtime_error(message);
        }
    }

    template <typename Function>
    void require_invalid_argument(Function operation, const std::string &message)
    {
        try
        {
            operation();
        }
        catch (const std::invalid_argument &)
        {
            return;
        }

        throw std::runtime_error(message);
    }

    void test_direct_construction()
    {
        HttpRequestBuilder builder;

        const HttpRequest request = builder
                                        .method("post")
                                        .path("/v1/orders")
                                        .query_param("dry_run", "true")
                                        .header("Accept", "application/json")
                                        .header("X-Trace-Id", "abc123")
                                        .body(R"({"item":"book","quantity":2})")
                                        .build();

        require(request.method() == "POST", "method should be stored in uppercase");
        require(request.path() == "/v1/orders", "path should match");
        require(
            request.params() ==
                std::unordered_map<std::string, std::string>{{"dry_run", "true"}},
            "query parameters should match");
        require(
            request.headers() ==
                std::unordered_map<std::string, std::string>{
                    {"Accept", "application/json"},
                    {"X-Trace-Id", "abc123"}},
            "headers should match");
        require(
            request.body() == R"({"item":"book","quantity":2})",
            "body should match");
    }

    void test_director_recipes()
    {
        HttpRequestBuilder builder;

        builder
            .method("POST")
            .path("/old")
            .query_param("old", "value")
            .header("Old-Header", "value")
            .body("old body");

        const HttpRequest get_request =
            ApiRequestDirector::make_json_get(&builder, "/v1/books");

        require(get_request.method() == "GET", "JSON GET should use GET");
        require(get_request.path() == "/v1/books", "JSON GET path should match");
        require(get_request.params().empty(), "JSON GET should reset query parameters");
        require(
            get_request.headers() ==
                std::unordered_map<std::string, std::string>{
                    {"Accept", "application/json"}},
            "JSON GET should contain only the Accept header");
        require(get_request.body().empty(), "JSON GET should not have a body");

        const HttpRequest post_request = ApiRequestDirector::make_json_post(
            &builder,
            "/v1/books",
            R"({"title":"Builder"})");

        require(post_request.method() == "POST", "JSON POST should use POST");
        require(post_request.path() == "/v1/books", "JSON POST path should match");
        require(post_request.params().empty(), "JSON POST should reset query parameters");
        require(
            post_request.headers() ==
                std::unordered_map<std::string, std::string>{
                    {"Accept", "application/json"},
                    {"Content-Type", "application/json"}},
            "JSON POST should contain exactly the JSON headers");
        require(
            post_request.body() == R"({"title":"Builder"})",
            "JSON POST body should match");
    }

    void test_duplicate_values_are_replaced()
    {
        HttpRequestBuilder builder;

        const HttpRequest request = builder
                                        .method("GET")
                                        .path("/v1/books")
                                        .header("Accept", "text/plain")
                                        .header("Accept", "application/json")
                                        .query_param("page", "1")
                                        .query_param("page", "2")
                                        .build();

        require(request.headers().size() == 1, "duplicate header should be replaced");
        require(
            request.headers().at("Accept") == "application/json",
            "latest header value should win");
        require(request.params().size() == 1, "duplicate query parameter should be replaced");
        require(
            request.params().at("page") == "2",
            "latest query parameter value should win");
    }

    void test_built_requests_are_independent()
    {
        HttpRequestBuilder builder;

        const HttpRequest request_a = builder
                                          .method("POST")
                                          .path("/v1/first")
                                          .header("X-Version", "1")
                                          .body("first")
                                          .build();

        const HttpRequest request_b = builder
                                          .path("/v1/second")
                                          .header("X-Version", "2")
                                          .body("second")
                                          .build();

        require(request_a.path() == "/v1/first", "request A path should not change");
        require(request_a.headers().at("X-Version") == "1", "request A header should not change");
        require(request_a.body() == "first", "request A body should not change");

        require(request_b.path() == "/v1/second", "request B path should reflect later changes");
        require(request_b.headers().at("X-Version") == "2", "request B header should reflect later changes");
        require(request_b.body() == "second", "request B body should reflect later changes");
    }

    void test_build_does_not_reset_builder()
    {
        HttpRequestBuilder builder;

        const HttpRequest first = builder.method("GET").path("/v1/books").build();
        const HttpRequest second = builder.header("X-Trace-Id", "abc123").build();

        require(first.method() == "GET", "first request should be valid");
        require(second.method() == "GET", "method should remain after build");
        require(second.path() == "/v1/books", "path should remain after build");
        require(
            second.headers().at("X-Trace-Id") == "abc123",
            "builder should remain configurable after build");
    }

    void test_validation()
    {
        require_invalid_argument(
            []
            {
                HttpRequestBuilder builder;
                builder.path("/v1/books").build();
            },
            "build without a method should throw std::invalid_argument");

        require_invalid_argument(
            []
            {
                HttpRequestBuilder builder;
                builder.method("GET").build();
            },
            "build without a path should throw std::invalid_argument");

        require_invalid_argument(
            []
            {
                HttpRequestBuilder builder;
                builder.method("GET").path("v1/books").build();
            },
            "a malformed path should throw std::invalid_argument");

        require_invalid_argument(
            []
            {
                HttpRequestBuilder builder;
                builder.header("", "value");
            },
            "an empty header name should throw std::invalid_argument immediately");

        require_invalid_argument(
            []
            {
                HttpRequestBuilder builder;
                builder.query_param("", "value");
            },
            "an empty query parameter name should throw std::invalid_argument immediately");

        require_invalid_argument(
            []
            {
                HttpRequestBuilder builder;
                builder.method("get").path("/v1/books").body("not allowed").build();
            },
            "a GET request with a body should throw std::invalid_argument");
    }
} // namespace

int main()
{
    try
    {
        test_direct_construction();
        test_director_recipes();
        test_duplicate_values_are_replaced();
        test_built_requests_are_independent();
        test_build_does_not_reset_builder();
        test_validation();
    }
    catch (const std::exception &error)
    {
        std::cerr << "Test failed: " << error.what() << '\n';
        return 1;
    }

    std::cout << "All builder tests passed.\n";
    return 0;
}
