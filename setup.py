from setuptools import setup

package_name = 'task2_vision_nav'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Khodor Assaad',
    maintainer_email='Khoderassaad77@gmail.com',
    description='Vision-guided TurtleBot3 navigation using OpenCV colour detection.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'target_follower = task2_vision_nav.target_follower:main',
        ],
    },
)
