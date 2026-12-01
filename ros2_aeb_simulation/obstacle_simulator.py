
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class ObstacleSimulator(Node):
    def __init__(self):
        super().__init__('obstacle_simulator')

        self.obstacle_position = 1000.0

        self.distance_pub = self.create_publisher(
            Float32, '/obstacle/distance', 10
        )

        self.position_sub = self.create_subscription(
            Float32,
            '/vehicle/position',
            self.position_callback,
            10
        )

        self.get_logger().info('Akadályszimulátor elindult.')

    def position_callback(self, msg):
        vehicle_position = float(msg.data)

        distance = max(
            0.0, self.obstacle_position - vehicle_position
        )

        distance_msg = Float32()
        distance_msg.data = float(distance)

        self.distance_pub.publish(distance_msg)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleSimulator()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
