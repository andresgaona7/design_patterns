#include "reference_solution.hpp"
#include <cassert>
#include <string>

int main() {
    assert(run_reference_solution() == "email:build complete|sms:build complete");
    return 0;
}
