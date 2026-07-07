#include "reference_solution.hpp"
#include <string>

class Command { public: virtual ~Command() = default; virtual std::string execute() const = 0; };
class Light { public: std::string turn_on() const { return "light:on"; } };
class TurnOnLight : public Command { const Light& light_; public: explicit TurnOnLight(const Light& light) : light_(light) {} std::string execute() const override { return light_.turn_on(); } };
class Button { const Command& command_; public: explicit Button(const Command& command) : command_(command) {} std::string press() const { return command_.execute(); } };

std::string run_reference_solution() { Light light; TurnOnLight command(light); return Button(command).press(); }
