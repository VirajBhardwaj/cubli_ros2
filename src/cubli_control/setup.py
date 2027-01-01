from setuptools import setup

setup(
    name='cubli_control', version='0.1.0', packages=['cubli_control'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/cubli_control']),
        ('share/cubli_control', ['package.xml']),
    ],
    install_requires=['setuptools'], zip_safe=True,
    maintainer='Viraj', maintainer_email='you@example.com',
    description='Motors, tilt estimate and balancing', license='MIT',
    # Each line makes one command: ros2 run cubli_control <name>
    entry_points={'console_scripts': [
        'example_listener = cubli_control.example_listener:main',
        'motor_test = cubli_control.motor_test:main',
        'tilt_estimator = cubli_control.tilt_estimator:main',
        'edge_balancer = cubli_control.edge_balancer:main',
        'corner_tilt_estimator = cubli_control.corner_tilt_estimator:main',
        'corner_balancer = cubli_control.corner_balancer:main',
        ]},
)
