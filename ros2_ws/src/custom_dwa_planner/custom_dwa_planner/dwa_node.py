import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
import math

class SimpleDWA(Node):
    def __init__(self):
        super().__init__('simple_dwa')
        self.get_logger().info("🚀 Custom DWA Node Started")

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.odom_cb, 10)
        self.create_subscription(LaserScan, '/scan', self.scan_cb, 10)
        self.create_subscription(PoseStamped, '/move_base_simple/goal', self.goal_cb, 10)


        self.current_pose = None
        self.goal_pose = None
        self.timer = self.create_timer(0.1, self.control_loop)
        self.use_sim_time = True

    def odom_cb(self, msg):
        self.current_pose = msg.pose.pose

    def scan_cb(self, msg):
        pass  # Lidar data not used yet

    def goal_cb(self, msg):
        self.goal_pose = msg.pose
        self.get_logger().info("🎯 Goal Received!")

    def control_loop(self):
        if self.current_pose is None or self.goal_pose is None:
            return

        twist = Twist()

        dx = self.goal_pose.position.x - self.current_pose.position.x
        dy = self.goal_pose.position.y - self.current_pose.position.y
        distance = math.sqrt(dx**2 + dy**2)

        # Extract current yaw from quaternion
        q = self.current_pose.orientation
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y**2 + q.z**2)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        # Target yaw (angle to goal)
        target_yaw = math.atan2(dy, dx)

        # Angular difference (normalize to [-pi, pi])
        yaw_error = target_yaw - yaw
        yaw_error = math.atan2(math.sin(yaw_error), math.cos(yaw_error))

        # Movement logic
        if distance > 0.1:
            twist.linear.x = 0.15
            twist.angular.z = 1.5 * yaw_error
        else:
            twist.linear.x = 0.0
            twist.angular.z = 0.0

        self.cmd_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = SimpleDWA()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
