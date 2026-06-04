from setuptools import find_packages, setup

package_name = 'controller_servo_bridge'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=[
        'setuptools',
        'pygame',
        'pyserial',
    ],
    zip_safe=True,
    maintainer='ros2',
    maintainer_email='ros2@todo.todo',
    description='ROS 2 bridge from joystick controller to Pico servo over serial',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'joystick_servo_pub = controller_servo_bridge.joystick_servo_pub:main',
            'pico_servo_sub = controller_servo_bridge.pico_servo_sub:main',
        ],
    },
)
