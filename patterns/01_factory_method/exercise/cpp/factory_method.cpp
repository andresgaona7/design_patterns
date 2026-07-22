#include <memory>
#include <string>

//* Product

class ReportFormatter
{
public:
    virtual ~ReportFormatter() = default;
    virtual std::string format(std::string title, std::string body) const = 0;
};

class MarkdownFormatter : public ReportFormatter
{
public:
    std::string format(std::string title, std::string body) const override
    {
        if (title.find_first_not_of(" \t\n\r\f\v") == std::string::npos)
        {
            throw std::invalid_argument("Title cannot be empty or contain only whitespace.");
        }

        return "# " + title + "\n\n" + body;
    }
};

class HtmlFormatter : public ReportFormatter
{
public:
    std::string format(std::string title, std::string body) const override
    {
        if (title.find_first_not_of(" \t\n\r\f\v") == std::string::npos)
        {
            throw std::invalid_argument("Title cannot be empty or contain only whitespace.");
        }

        return "<h1>" + title + "</h1><p>" + body + "</p>";
    }
};

//* Factory

class ReportExporter
{
public:
    virtual ~ReportExporter() = default;
    std::string export_report(std::string title, std::string body)
    {
        std::string output = "BEGIN REPORT\n";
        output = output + create_formatter()->format(title, body);
        output = output + "\nEND REPORT";
        return output;
    }

private:
    virtual std::unique_ptr<ReportFormatter> create_formatter() const = 0;
};

class MarkdownExporter : public ReportExporter
{
private:
    std::unique_ptr<ReportFormatter> create_formatter() const override
    {
        return std::make_unique<MarkdownFormatter>();
    }
};

class HtmlExporter : public ReportExporter
{
private:
    std::unique_ptr<ReportFormatter> create_formatter() const override
    {
        return std::make_unique<HtmlFormatter>();
    }
};
