
import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String


class AEBController(Node):
    def __init__(self):
        super().__init__('aeb_controller')

        self.speed = None
        self.distance = None

        # A szimuláció beállításai
        self.max_deceleration = 7.0  # m/s^2
        self.reaction_time = 0.5     # másodperc
        self.safety_distance = 5.0   # méter
        self.warning_ttc = 5.0       # másodperc

        self.state = 'SAFE'
        self.braking_active = False

        self.speed_sub = self.create_subscription(
            Float32,
            '/vehicle/speed',
            self.speed_callback,
            10
        )

        self.distance_sub = self.create_subscription(
            Float32,
            '/obstacle/distance',
            self.distance_callback,
            10
        )

        self.brake_pub = self.create_publisher(
            Float32, '/vehicle/brake_command', 10
        )

        self.status_pub = self.create_publisher(
            String, '/aeb/status', 10
        )

        self.ttc_pub = self.create_publisher(
            Float32, '/aeb/ttc', 10
        )

        self.timer = self.create_timer(0.1, self.update)

        self.get_logger().info('AEB vezérlő elindult.')

    def speed_callback(self, msg):
        self.speed = max(0.0, float(msg.data))

    def distance_callback(self, msg):
        self.distance = max(0.0, float(msg.data))

    def update(self):
        # Várunk, amíg mindkét szimulátortól kapunk adatot
        if self.speed is None or self.distance is None:
            return

        # Ütközésig hátralévő idő
        if self.speed > 0.01:
            ttc = self.distance / self.speed
        else:
            ttc = math.inf

        # Szükséges megállási távolság
        reaction_distance = self.speed * self.reaction_time

        braking_distance = (
            self.speed ** 2 / (2 * self.max_deceleration)
        )

        stopping_distance = (
            reaction_distance
            + braking_distance
            + self.safety_distance
        )

        brake_command = 0.0

        # Állapot meghatározása
        if self.speed <= 0.01:
            new_state = 'STOPPED'

        elif self.braking_active or self.distance <= stopping_distance:
            new_state = 'BRAKING'
            self.braking_active = True
            brake_command = self.max_deceleration

        elif ttc <= self.warning_ttc:
            new_state = 'WARNING'

        else:
            new_state = 'SAFE'

        # Állapotváltozás naplózása
        if new_state != self.state:
            self.state = new_state

            self.get_logger().info(
                f'AEB állapot: {self.state} | '
                f'Távolság: {self.distance:.2f} m | '
                f'Sebesség: {self.speed * 3.6:.2f} km/h | '
                f'TTC: {ttc:.2f} s'
            )

        # Fékezési parancs publikálása
        brake_msg = Float32()
        brake_msg.data = float(brake_command)
        self.brake_pub.publish(brake_msg)

        # Állapot publikálása
        status_msg = String()
        status_msg.data = self.state
        self.status_pub.publish(status_msg)

        # TTC publikálása
        ttc_msg = Float32()
        ttc_msg.data = float(ttc)
        self.ttc_pub.publish(ttc_msg)


def main(args=None):
    rclpy.init(args=args)
    node = AEBController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
