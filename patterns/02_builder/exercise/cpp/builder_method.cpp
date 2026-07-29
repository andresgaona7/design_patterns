#include <cctype>
#include <utility>
#include <string>
#include <algorithm>
#include <stdexcept>
#include <unordered_map>

class HttpRequest
{
private:
    std::string method_;
    std::string path_;
    std::unordered_map<std::string, std::string> params_;
    std::unordered_map<std::string, std::string> header_;
    std::string body_;

public:
    HttpRequest(
        std::string method,
        std::string path,
        std::unordered_map<std::string, std::string> params,
        std::unordered_map<std::string, std::string> headers,
        std::string body)
        : method_(std::move(method)),
          path_(std::move(path)),
          params_(std::move(params)),
          header_(std::move(headers)),
          body_(std::move(body))
    {
    }

    const std::string &method() const
    {
        return method_;
    }

    const std::string &path() const
    {
        return path_;
    }

    const std::unordered_map<std::string, std::string> &params() const
    {
        return params_;
    }

    const std::unordered_map<std::string, std::string> &headers() const
    {
        return header_;
    }

    const std::string &body() const
    {
        return body_;
    }
};

class RequestBuilder
{
public:
    virtual ~RequestBuilder() = default;
    virtual RequestBuilder &method(std::string method) = 0;
    virtual RequestBuilder &path(std::string path) = 0;
    virtual RequestBuilder &query_param(std::string key, std::string value) = 0;
    virtual RequestBuilder &header(std::string key, std::string value) = 0;
    virtual RequestBuilder &body(std::string body) = 0;
    virtual RequestBuilder &reset() = 0;
    virtual HttpRequest build() const = 0;
};

class HttpRequestBuilder : public RequestBuilder
{
private:
    std::string method_;
    std::string path_;
    std::unordered_map<std::string, std::string> params_;
    std::unordered_map<std::string, std::string> header_;
    std::string body_;

    static std::string ToUpper(std::string str)
    {
        std::transform(str.begin(), str.end(), str.begin(), [](unsigned char c)
                       { return std::toupper(c); });

        return str;
    }

public:
    HttpRequestBuilder()
    {
        method_ = "";
        path_ = "";
        params_ = {};
        header_ = {};
        body_ = "";
    }

    RequestBuilder &method(std::string method) override
    {
        method_ = ToUpper(method);
        return *this;
    }

    RequestBuilder &path(std::string path) override
    {
        path_ = path;
        return *this;
    }

    RequestBuilder &query_param(std::string key, std::string value) override
    {
        if (key.empty())
        {
            throw std::invalid_argument("Query parameter name cannot be empty");
        }

        params_[key] = value;
        return *this;
    }

    RequestBuilder &header(std::string key, std::string value) override
    {
        if (key.empty())
        {
            throw std::invalid_argument("Header name cannot be empty");
        }

        header_[key] = value;
        return *this;
    }

    RequestBuilder &body(std::string body) override
    {
        body_ = body;
        return *this;
    }

    RequestBuilder &reset() override
    {
        method_ = "";
        path_ = "";
        params_ = {};
        header_ = {};
        body_ = "";
        return *this;
    }

    HttpRequest build() const override
    {
        if (method_.empty())
        {
            throw std::invalid_argument("HTTP method cannot be empty");
        }

        if (path_.empty() || path_[0] != '/')
        {
            throw std::invalid_argument("Path must start with '/'");
        }

        if (method_ == "GET" && !body_.empty())
        {
            throw std::invalid_argument("GET requests cannot have a body");
        }

        return HttpRequest(method_, path_, params_, header_, body_);
    }
};

class ApiRequestDirector
{
public:
    static HttpRequest make_json_get(RequestBuilder *builder, std::string path)
    {
        builder->reset();
        builder->method("GET");
        builder->path(path);
        builder->header("Accept", "application/json");

        return builder->build();
    }

    static HttpRequest make_json_post(RequestBuilder *builder, std::string path, std::string json_body)
    {
        builder->reset();
        builder->method("POST");
        builder->path(path);
        builder->header("Accept", "application/json");
        builder->header("Content-Type", "application/json");
        builder->body(json_body);

        return builder->build();
    }
};
