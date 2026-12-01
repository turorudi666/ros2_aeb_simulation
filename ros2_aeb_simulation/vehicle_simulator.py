
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class VehicleSimulator(Node):
    def __init__(self):
        super().__init__('vehicle_simulator')

        self.speed = 50.0 / 3.6  # Kezdeti sebesség: 50 km/h
        self.position = 0.0
        self.dt = 0.1

        self.speed_pub = self.create_publisher(
            Float32, '/vehicle/speed', 10
        )
        self.position_pub = self.create_publisher(
            Float32, '/vehicle/position', 10
        )

        self.brake_sub = self.create_subscription(
            Float32, '/vehicle/brake_command',
            self.brake_callback, 10
        )

        self.brake_deceleration = 0.0

        self.timer = self.create_timer(self.dt, self.update)

        self.get_logger().info('Járműszimulátor elindult.')

    def brake_callback(self, msg):
        self.brake_deceleration = max(0.0, min(float(msg.data), 9.0))

    def update(self):
        self.speed = max(
            0.0, self.speed - self.brake_deceleration * self.dt
        )

        self.position += self.speed * self.dt

        speed_msg = Float32()
        speed_msg.data = float(self.speed)
        self.speed_pub.publish(speed_msg)

        position_msg = Float32()
        position_msg.data = float(self.position)
        self.position_pub.publish(position_msg)


def main(args=None):
    rclpy.init(args=args)
    node = VehicleSimulator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
