#include "reference_solution.hpp"
#include <memory>
#include <string>

class Notifier { public: virtual ~Notifier() = default; virtual std::string send(const std::string& message) const = 0; };
class EmailNotifier : public Notifier { public: std::string send(const std::string& message) const override { return "email:" + message; } };
class SmsDecorator : public Notifier { const Notifier& wrapped_; public: explicit SmsDecorator(const Notifier& wrapped) : wrapped_(wrapped) {} std::string send(const std::string& message) const override { return wrapped_.send(message) + "|sms:" + message; } };

std::string run_reference_solution() { EmailNotifier email; SmsDecorator both(email); return both.send("deploy"); }
