#include "reference_solution.hpp"
#include <string>

class Clock { public: virtual ~Clock() = default; virtual std::string today() const = 0; };
class FixedClock : public Clock { public: std::string today() const override { return "2026-07-07"; } };
class ReportService { const Clock& clock_; public: explicit ReportService(const Clock& clock) : clock_(clock) {} std::string title() const { return "Report for " + clock_.today(); } };

std::string run_reference_solution() { FixedClock clock; return ReportService(clock).title(); }
