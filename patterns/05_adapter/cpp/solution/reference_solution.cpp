#include "reference_solution.hpp"
#include <string>

class LegacyTemperatureSensor { public: double read_fahrenheit() const { return 77.0; } };
class CelsiusSensorAdapter { LegacyTemperatureSensor legacy_; public: explicit CelsiusSensorAdapter(LegacyTemperatureSensor legacy) : legacy_(legacy) {} double read_celsius() const { return (legacy_.read_fahrenheit() - 32) * 5 / 9; } };

std::string run_reference_solution() { return std::to_string(CelsiusSensorAdapter(LegacyTemperatureSensor{}).read_celsius()); }
