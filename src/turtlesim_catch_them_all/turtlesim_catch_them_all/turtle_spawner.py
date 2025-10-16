#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from functools import partial
import random, math

from turtlesim.srv import Spawn, Kill
from my_robot_interfaces.msg import Turtle, TurtleArray
from my_robot_interfaces.srv import CatchTurtle  # Request: string name; Response: bool success

class TurtleSpawnerNode(Node):
    def __init__(self):
        super().__init__("turtle_spawner")
        self.declare_parameter('turtle_name_prefix', 'turtle')
        self.declare_parameter('spawn_frequency', 2.0)  # secunde
        self.turtle_name_prefix_ = self.get_parameter('turtle_name_prefix').get_parameter_value().string_value
        spawn_period = float(self.get_parameter('spawn_frequency').get_parameter_value().double_value)

        self.turtle_counter_ = 0
        self.alive_turtles_ = []

        self.alive_turtles_pub_ = self.create_publisher(TurtleArray, "alive_turtles", 10)
        self.spawn_client_ = self.create_client(Spawn, "/spawn")
        self.kill_client_  = self.create_client(Kill,  "/kill")
        self.catch_srv_    = self.create_service(CatchTurtle, "catch_turtle", self.on_catch_turtle)

        self.spawn_timer_  = self.create_timer(spawn_period, self.spawn_new_turtle)

    def publish_alive(self):
        msg = TurtleArray()
        msg.turtles = self.alive_turtles_
        self.alive_turtles_pub_.publish(msg)

    def spawn_new_turtle(self):
        self.turtle_counter_ += 1
        name  = f"{self.turtle_name_prefix_}{self.turtle_counter_}"
        x     = random.uniform(0.5, 10.5)
        y     = random.uniform(0.5, 10.5)
        theta = random.uniform(0.0, 2.0 * math.pi)
        self.call_spawn(name, x, y, theta)

    def call_spawn(self, name, x, y, theta):
        while not self.spawn_client_.wait_for_service(1.0):
            if not rclpy.ok(): return
            self.get_logger().info("Waiting for /spawn...")
        req = Spawn.Request()
        req.x, req.y, req.theta, req.name = x, y, theta, name
        fut = self.spawn_client_.call_async(req)
        fut.add_done_callback(partial(self._after_spawn, req=req))

    def _after_spawn(self, fut, req: Spawn.Request):
        try:
            res = fut.result()
            if res.name:
                t = Turtle()
                t.name, t.x, t.y, t.theta = res.name, req.x, req.y, req.theta
                self.alive_turtles_.append(t)
                self.publish_alive()
                self.get_logger().info(f"Spawned {res.name} at ({req.x:.2f}, {req.y:.2f})")
        except Exception as e:
            self.get_logger().error(f"/spawn failed: {e}")

    def on_catch_turtle(self, request: CatchTurtle.Request, response: CatchTurtle.Response):
        name = request.name
        idx = next((i for i, t in enumerate(self.alive_turtles_) if t.name == name), -1)
        if idx == -1:
            response.success = False
            return response

        while not self.kill_client_.wait_for_service(1.0):
            if not rclpy.ok(): break
            self.get_logger().warn("Waiting for /kill...")
        kreq = Kill.Request(); kreq.name = name
        fut = self.kill_client_.call_async(kreq)

        def _after_kill(f):
            try:
                _ = f.result()
                self.alive_turtles_.pop(idx)
                self.publish_alive()
                self.get_logger().info(f"Killed {name}")
            except Exception as e:
                self.get_logger().error(f"/kill failed: {e}")

        fut.add_done_callback(_after_kill)

        response.success = True
        return response

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(TurtleSpawnerNode())
    rclpy.shutdown()

if __name__ == "__main__":
    main()
