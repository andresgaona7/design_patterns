#include "factory_method.cpp"

#include <memory>
#include <string>
#include <cassert>
#include <stdexcept>

int main()
{
    assert(MarkdownExporter{}.export_report("Build 42", "Passed") == "BEGIN REPORT\n# Build 42\n\nPassed\nEND REPORT");
    assert(HtmlExporter{}.export_report("Build 42", "Passed") == "BEGIN REPORT\n<h1>Build 42</h1><p>Passed</p>\nEND REPORT");

    bool rejected_blank_title = false;
    try
    {
        MarkdownExporter{}.export_report("   ", "Passed");
    }
    catch (const std::invalid_argument &)
    {
        rejected_blank_title = true;
    }
    assert(rejected_blank_title);

    class PlainTextFormatter final : public ReportFormatter
    {
    public:
        std::string format(std::string title, std::string body) const override
        {
            return title + ": " + body;
        }
    };

    class PlainTextExporter final : public ReportExporter
    {
    private:
        std::unique_ptr<ReportFormatter> create_formatter() const override
        {
            return std::make_unique<PlainTextFormatter>();
        }
    };

    assert(PlainTextExporter{}.export_report("Build 42", "Passed") == "BEGIN REPORT\nBuild 42: Passed\nEND REPORT");
}