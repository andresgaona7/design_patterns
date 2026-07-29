#include "example.hpp"
#include <string>
#include <vector>

struct Report
{
    std::string title;
    std::vector<std::string> sections;
    std::string footer;
};

class ReportBuilder
{
    Report report_{"Untitled", {}, ""};

public:
    ReportBuilder &titled(std::string title)
    {
        report_.title = std::move(title);
        return *this;
    }

    ReportBuilder &add_section(std::string section)
    {
        report_.sections.push_back(std::move(section));
        return *this;
    }

    ReportBuilder &with_footer(std::string footer)
    {
        report_.footer = std::move(footer);
        return *this;
    }

    Report build() const
    {
        return report_;
    }
};

std::string run_example()
{
    auto report = ReportBuilder().titled("Sprint").add_section("Done").with_footer("v1").build();
    return report.title + ":" + report.sections.at(0) + ":" + report.footer;
}
