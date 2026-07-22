#include "example.hpp"
#include <memory>
#include <string>

class Notification
{
public:
    virtual ~Notification() = default;
    virtual std::string send(const std::string &message) const = 0;
};

class EmailNotification : public Notification
{
public:
    std::string send(const std::string &message) const override
    {
        return "email:" + message;
    }
};

class SmsNotification : public Notification
{
public:
    std::string send(const std::string &message) const override
    {
        return "sms:" + message;
    }
};

class NotificationCreator
{
public:
    virtual ~NotificationCreator() = default;
    std::string notify(const std::string &message) const
    {
        return create()->send(message);
    }

private:
    virtual std::unique_ptr<Notification> create() const = 0;
};

class EmailCreator : public NotificationCreator
{
private:
    std::unique_ptr<Notification> create() const override
    {
        return std::make_unique<EmailNotification>();
    }
};

class SmsCreator : public NotificationCreator
{
private:
    std::unique_ptr<Notification> create() const override
    {
        return std::make_unique<SmsNotification>();
    }
};

std::string run_example()
{
    return EmailCreator().notify("build complete") + "|" + SmsCreator().notify("build complete");
}
