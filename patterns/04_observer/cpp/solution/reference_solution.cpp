#include "reference_solution.hpp"
#include <string>
#include <vector>

class Subscriber { public: virtual ~Subscriber() = default; virtual void update(const std::string& event) = 0; };
class AuditLog : public Subscriber { public: std::vector<std::string> events; void update(const std::string& event) override { events.push_back(event); } };
class EventStream { std::vector<Subscriber*> subscribers_; public: void subscribe(Subscriber& subscriber) { subscribers_.push_back(&subscriber); } void publish(const std::string& event) { for (auto* subscriber : subscribers_) subscriber->update(event); } };

std::string run_reference_solution() { AuditLog log; EventStream stream; stream.subscribe(log); stream.publish("order-paid"); return log.events.at(0); }
