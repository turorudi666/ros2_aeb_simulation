from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32, String
from visualization_msgs.msg import Marker, MarkerArray


class AEBVisualizer(Node):
    def __init__(self):
        super().__init__('aeb_visualizer')

        self.tf_broadcaster = TransformBroadcaster(self)

        self.vehicle_position = 0.0
        self.vehicle_speed = 0.0
        self.obstacle_distance = None
        self.obstacle_position = None
        self.aeb_status = 'SAFE'

        self.marker_pub = self.create_publisher(
            MarkerArray, '/aeb/markers', 10
        )

        self.create_subscription(
            Float32, '/vehicle/position',
            self.position_callback, 10
        )

        self.create_subscription(
            Float32, '/vehicle/speed',
            self.speed_callback, 10
        )

        self.create_subscription(
            Float32, '/obstacle/distance',
            self.distance_callback, 10
        )

        self.create_subscription(
            String, '/aeb/status',
            self.status_callback, 10
        )

        self.timer = self.create_timer(0.1, self.update)

        self.get_logger().info('AEB vizualizáció elindult.')

    
    def position_callback(self, msg):
        self.vehicle_position = float(msg.data)

        transform = TransformStamped()
        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = 'map'
        transform.child_frame_id = 'vehicle_frame'

        transform.transform.translation.x = self.vehicle_position
        transform.transform.translation.y = 0.0
        transform.transform.translation.z = 0.0

        transform.transform.rotation.w = 1.0

        self.tf_broadcaster.sendTransform(transform)


    def speed_callback(self, msg):
        self.vehicle_speed = float(msg.data)

    def distance_callback(self, msg):
        self.obstacle_distance = float(msg.data)


        if self.obstacle_distance > 0.0:
            self.obstacle_position = (
                self.vehicle_position + self.obstacle_distance
            )

    def status_callback(self, msg):
        self.aeb_status = msg.data

    def create_box(self, marker_id, x, y, sx, sy, sz, color):
        marker = Marker()
        marker.header.frame_id = 'map'
        marker.header.stamp = self.get_clock().now().to_msg()

        marker.ns = 'aeb_objects'
        marker.id = marker_id
        marker.type = Marker.CUBE
        marker.action = Marker.ADD

        marker.pose.position.x = float(x)
        marker.pose.position.y = float(y)
        marker.pose.position.z = sz / 2.0
        marker.pose.orientation.w = 1.0

        marker.scale.x = float(sx)
        marker.scale.y = float(sy)
        marker.scale.z = float(sz)

        marker.color.r = float(color[0])
        marker.color.g = float(color[1])
        marker.color.b = float(color[2])
        marker.color.a = 1.0

        return marker

    def create_text(self, marker_id, x, y, z, text):
        marker = Marker()
        marker.header.frame_id = 'map'
        marker.header.stamp = self.get_clock().now().to_msg()

        marker.ns = 'aeb_labels'
        marker.id = marker_id
        marker.type = Marker.TEXT_VIEW_FACING
        marker.action = Marker.ADD

        marker.pose.position.x = float(x)
        marker.pose.position.y = float(y)
        marker.pose.position.z = float(z)
        marker.pose.orientation.w = 1.0

        marker.scale.z = 1.0

        marker.color.r = 1.0
        marker.color.g = 1.0
        marker.color.b = 1.0
        marker.color.a = 1.0

        marker.text = text
        return marker

    def update(self):
        if self.obstacle_position is None:
            return

        markers = MarkerArray()

        colors = {
            'SAFE': (0.0, 0.8, 0.2),
            'WARNING': (1.0, 0.8, 0.0),
            'BRAKING': (1.0, 0.4, 0.0),
            'STOPPED': (0.0, 0.4, 1.0)
        }

        vehicle_color = colors.get(
            self.aeb_status, (0.0, 0.8, 0.2)
        )

        # Jármű
        markers.markers.append(
            self.create_box(
                0, self.vehicle_position, 0.0,
                4.0, 2.0, 1.5, vehicle_color
            )
        )

        # Akadály
        markers.markers.append(
            self.create_box(
                1, self.obstacle_position, 0.0,
                3.0, 3.0, 2.0, (1.0, 0.0, 0.0)
            )
        )

        # Jármű információi
        speed_kmh = self.vehicle_speed * 3.6

        vehicle_text = (
            f'Sebesseg: {speed_kmh:.1f} km/h\n'
            f'AEB: {self.aeb_status}'
        )

        markers.markers.append(
            self.create_text(
                2, self.vehicle_position, -5.0, 3.5,
                vehicle_text
            )
        )

        # Akadály információi
        distance = self.obstacle_distance
        distance_text = f'Tavolsag: {distance:.1f} m'

        markers.markers.append(
            self.create_text(
                3, self.obstacle_position, 5.0, 3.5,
                distance_text
            )
        )

        self.marker_pub.publish(markers)


def main(args=None):
    rclpy.init(args=args)
    node = AEBVisualizer()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
