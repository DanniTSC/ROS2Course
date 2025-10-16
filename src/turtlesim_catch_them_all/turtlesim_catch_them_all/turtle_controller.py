#!/usr/bin/env python3
import rclpy, math
from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist
from my_robot_interfaces.msg import Turtle, TurtleArray
from my_robot_interfaces.srv import CatchTurtle

class TurtleControllerNode(Node):
    def __init__(self):
        super().__init__("turtle_controller")
        self.declare_parameter('catch_closest_turtle_first', True)
        self.catch_closest_ = self.get_parameter('catch_closest_turtle_first').get_parameter_value().bool_value
        self.pose_: Pose | None = None
        self.target_: Turtle | None = None

        self.cmd_pub_   = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.pose_sub_  = self.create_subscription(Pose, "/turtle1/pose", self.on_pose, 10)
        self.list_sub_  = self.create_subscription(TurtleArray, "alive_turtles", self.on_alive_list, 10)
        self.catch_cli_ = self.create_client(CatchTurtle, "catch_turtle")

        self.timer_ = self.create_timer(0.02, self.control_loop)  

    def on_pose(self, pose: Pose):
        self.pose_ = pose

        def on_alive_list(self, arr: TurtleArray):
            if self.pose_ is None or len(arr.turtles) == 0:
                self.target_ = None
                return
            if self.catch_closest_:
                self.target_ = min(arr.turtles, key=lambda t: (t.x - self.pose_.x)**2 + (t.y - self.pose_.y)**2)
            else:
                self.target_ = arr.turtles[0]

    def control_loop(self):
        if self.pose_ is None or self.target_ is None:
            return

        dx = self.target_.x - self.pose_.x
        dy = self.target_.y - self.pose_.y
        dist = math.hypot(dx, dy)

        cmd = Twist()
        if dist > 0.3:
            cmd.linear.x = 2.0 * dist
            goal = math.atan2(dy, dx)
            diff = goal - self.pose_.theta
            if diff > math.pi:  diff -= 2.0 * math.pi
            if diff < -math.pi: diff += 2.0 * math.pi
            cmd.angular.z = 6.0 * diff
        else:
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            self._call_catch(self.target_.name)
            self.target_ = None

        self.cmd_pub_.publish(cmd)

    def _call_catch(self, name: str):
        while not self.catch_cli_.wait_for_service(0.5):
            if not rclpy.ok(): return
            self.get_logger().warn("Waiting for catch_turtle...")
        req = CatchTurtle.Request(); req.name = name
        fut = self.catch_cli_.call_async(req)
        fut.add_done_callback(lambda f: self.get_logger().info(
            f"Caught {name}" if getattr(f.result(), 'success', False) else f"Failed to catch {name}"
        ))

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(TurtleControllerNode())
    rclpy.shutdown()

if __name__ == "__main__":
    main()
