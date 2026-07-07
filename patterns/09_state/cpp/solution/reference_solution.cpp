#include "reference_solution.hpp"
#include <memory>
#include <string>

class OrderState { public: virtual ~OrderState() = default; virtual std::unique_ptr<OrderState> next() const = 0; virtual std::string label() const = 0; };
class Shipped : public OrderState { public: std::unique_ptr<OrderState> next() const override { return std::make_unique<Shipped>(); } std::string label() const override { return "shipped"; } };
class Paid : public OrderState { public: std::unique_ptr<OrderState> next() const override { return std::make_unique<Shipped>(); } std::string label() const override { return "paid"; } };
class Draft : public OrderState { public: std::unique_ptr<OrderState> next() const override { return std::make_unique<Paid>(); } std::string label() const override { return "draft"; } };
class Order { std::unique_ptr<OrderState> state_ = std::make_unique<Draft>(); public: std::string advance() { state_ = state_->next(); return state_->label(); } };

std::string run_reference_solution() { Order order; return order.advance() + "|" + order.advance(); }
