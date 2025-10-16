#include "rclcpp/rclcpp.hpp"

class MyNode : public rclcpp::Node
{
public:
    MyNode() : Node("cpp_test"), counter_(0)
    {
        RCLCPP_INFO(this -> get_logger(), "Hello world");
        timer_ = this->create_wall_timer(std::chrono::seconds(1),
                                std::bind(&MyNode::timerCallBack, this));
    }
private:
    void timerCallBack(){
        RCLCPP_INFO(this->get_logger(),"hello %d", counter_);
        counter_++;
    }    

    rclcpp::TimerBase::SharedPtr timer_;
    int counter_;
};



int main(int argc, char** argv){
    rclcpp::init(argc, argv);
    auto node = std::make_shared<MyNode>();
    RCLCPP_INFO(node->get_logger(), "Hellp world!");
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}