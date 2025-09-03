from setuptools import find_packages, setup

package_name = 'vision_to_televuer'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'opencv-python', 'cv_bridge', 'pyzmq', 'websocket-client'],

    zip_safe=True,
    maintainer='icatheon',
    maintainer_email='chaeeun@knu.ac.kr',
    description='ROS2 to TeleVuer bridge for Kinova camera streaming via ZeroMQ',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'vision_to_televuer = vision_to_televuer.vision_to_televuer:main'
        ],
    },
)
