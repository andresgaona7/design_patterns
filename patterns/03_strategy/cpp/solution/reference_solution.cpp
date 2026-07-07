#include "reference_solution.hpp"
#include <memory>
#include <string>

class PricingStrategy { public: virtual ~PricingStrategy() = default; virtual double total(double subtotal) const = 0; };
class RegularPricing : public PricingStrategy { public: double total(double subtotal) const override { return subtotal; } };
class HolidayDiscount : public PricingStrategy { public: double total(double subtotal) const override { return subtotal * 0.8; } };
class Cart { const PricingStrategy& pricing_; public: explicit Cart(const PricingStrategy& pricing) : pricing_(pricing) {} double checkout(double subtotal) const { return pricing_.total(subtotal); } };

std::string run_reference_solution() { RegularPricing regular; HolidayDiscount holiday; return std::to_string(Cart(regular).checkout(100)) + "|" + std::to_string(Cart(holiday).checkout(100)); }
