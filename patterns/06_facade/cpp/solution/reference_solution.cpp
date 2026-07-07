#include "reference_solution.hpp"
#include <string>

class Authenticator { public: std::string token_for(const std::string& user) const { return "token:" + user; } };
class Permissions { public: bool allowed(const std::string& token, const std::string& action) const { return token.rfind("token:", 0) == 0 && action == "read"; } };
class Audit { public: std::string record(const std::string& action) const { return "audit:" + action; } };
class AccessFacade { Authenticator auth_; Permissions permissions_; Audit audit_; public: std::string can_read(const std::string& user) const { auto token = auth_.token_for(user); return permissions_.allowed(token, "read") ? audit_.record("read") : "denied"; } };

std::string run_reference_solution() { return AccessFacade().can_read("ada"); }
