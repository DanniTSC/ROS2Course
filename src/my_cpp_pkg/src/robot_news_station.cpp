#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/msg/string.hpp"

using namespace std::chrono_literals;


class RobotNewsStation : public rclcpp::Node // MODIFY NAME
{
public:
    RobotNewsStation() : Node("robots_news_station"), robot_name_("CPP30") // MODIFY NAME
    {
        publisher_ = this->create_publisher<example_interfaces::msg::String>("robot_news", 10);
        timer_ = this->create_wall_timer(0.5s, std::bind(&RobotNewsStation::publishNews, this));
        RCLCPP_INFO(this->get_logger(), "ROBOTS HAS STARTED");
    }

private: 
    void publishNews(){
        auto msg = example_interfaces::msg::String();
        msg.data = std::string(" HI THIS IS ") + std::string(robot_name_);
        publisher_->publish(msg);
    }

    std::string robot_name_;
    rclcpp::Publisher<example_interfaces::msg::String>::SharedPtr publisher_;
    rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<RobotNewsStation>(); // MODIFY NAME
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}
