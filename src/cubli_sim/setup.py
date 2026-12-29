from setuptools import setup

setup(
    name='cubli_sim', version='0.1.0', packages=['cubli_sim'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/cubli_sim']),
        ('share/cubli_sim', ['package.xml']),
        ('share/cubli_sim/launch', ['launch/sim.launch.py']),
    ],
    install_requires=['setuptools'], zip_safe=True,
    maintainer='Viraj', maintainer_email='you@example.com',
    description='MuJoCo physics with ROS2 topics', license='MIT',
    entry_points={'console_scripts': ['sim_node = cubli_sim.sim_node:main']},
)
