#include "reference_solution.hpp"
#include <cassert>
#include <string>

int main() {
    assert(run_reference_solution() == "email:deploy|sms:deploy");
    return 0;
}
