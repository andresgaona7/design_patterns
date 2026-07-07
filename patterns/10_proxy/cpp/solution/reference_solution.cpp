#include "reference_solution.hpp"
#include <map>
#include <string>

class WeatherClient { public: virtual ~WeatherClient() = default; virtual std::string forecast(const std::string& city) = 0; };
class RemoteWeatherClient : public WeatherClient { public: std::string forecast(const std::string& city) override { return "sunny:" + city; } };
class CachedWeatherProxy : public WeatherClient { WeatherClient& remote_; std::map<std::string, std::string> cache_; public: explicit CachedWeatherProxy(WeatherClient& remote) : remote_(remote) {} std::string forecast(const std::string& city) override { auto it = cache_.find(city); if (it == cache_.end()) it = cache_.emplace(city, remote_.forecast(city)).first; return it->second; } };

std::string run_reference_solution() { RemoteWeatherClient remote; CachedWeatherProxy proxy(remote); return proxy.forecast("Taipei"); }
