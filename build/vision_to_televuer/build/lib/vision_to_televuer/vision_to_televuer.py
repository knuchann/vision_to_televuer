import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from multiprocessing import shared_memory

class VisionToSharedMemory(Node):
    def __init__(self, shm_name="televuer_img", camera_shape=(480, 640, 3), binocular=True):
        """
        ROS2 카메라 이미지를 받아서 TeleVuer용 공유메모리에 넣어주는 노드.
        :param shm_name: 공유메모리 이름
        :param camera_shape: 카메라 해상도 (height, width, channels)
        :param binocular: True면 좌우 이미지를 붙여서 공유메모리 생성
        """
        super().__init__('vision_to_shared_memory')
        self.bridge = CvBridge()

        # ROS2 구독
        self.subscription = self.create_subscription(
            Image,
            '/camera/color/image_raw',
            self.listener_callback,
            10
        )
        self.get_logger().info("VisionToSharedMemory 노드 시작! (공유메모리 연동)")

        # binocular 모드일 경우 width를 2배로
        self.binocular = binocular
        if self.binocular:
            self.img_shape = (camera_shape[0], camera_shape[1]*2, camera_shape[2])
        else:
            self.img_shape = camera_shape

        # 공유메모리 생성
        self.shm = shared_memory.SharedMemory(create=True, size=np.prod(self.img_shape), name=shm_name)
        self.shm_array = np.ndarray(self.img_shape, dtype=np.uint8, buffer=self.shm.buf)

    def listener_callback(self, msg):
        # ROS Image -> OpenCV BGR
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        # binocular이면 좌우로 붙임
        if self.binocular:
            frame_resized = cv2.resize(frame, (self.img_shape[1]//2, self.img_shape[0]))
            frame_combined = np.concatenate([frame_resized, frame_resized], axis=1)  # 좌우 복제
        else:
            frame_combined = cv2.resize(frame, (self.img_shape[1], self.img_shape[0]))

        # 공유메모리에 복사
        np.copyto(self.shm_array, frame_combined)

        # (디버깅용) OpenCV 창에도 띄움
        cv2.imshow("RGB Stream", frame_combined)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)

    # 카메라 해상도와 binocular 여부 맞춰서 생성
    camera_height = 480
    camera_width = 640
    binocular_mode = True

    node = VisionToSharedMemory(
        shm_name="televuer_img",
        camera_shape=(camera_height, camera_width, 3),
        binocular=binocular_mode
    )
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    cv2.destroyAllWindows()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
