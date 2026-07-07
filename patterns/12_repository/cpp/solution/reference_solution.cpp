#include "reference_solution.hpp"
#include <map>
#include <string>

struct User { int id; std::string name; };
class UserRepository { std::map<int, User> users_; public: void add(User user) { users_[user.id] = std::move(user); } User get(int id) const { return users_.at(id); } };

std::string run_reference_solution() { UserRepository repo; repo.add(User{1, "Ada"}); return repo.get(1).name; }
