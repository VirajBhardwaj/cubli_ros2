# ROS2 Humble desktop (includes RViz) + MuJoCo physics.
FROM osrf/ros:humble-desktop
ARG UID=1000
ARG GID=1000
RUN apt-get update && apt-get install -y --no-install-recommends python3-pip nano \
 && rm -rf /var/lib/apt/lists/*
# Humble uses Python 3.10, and 3.17.0 is the newest MuJoCo for it.
# numpy stays below 2 because ROS2 Humble was built against numpy 1.x
RUN pip3 install "mujoco==3.17.0" "numpy<2"
# Same user id as on your laptop, so files made in the container belong to you.
RUN (getent group $GID || groupadd -g $GID dev) \
 && useradd -m -u $UID -g $GID -s /bin/bash dev
USER dev
RUN echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc \
 && echo '[ -f ~/cubli_ros2/install/setup.bash ] && source ~/cubli_ros2/install/setup.bash' >> ~/.bashrc
WORKDIR /home/dev/cubli_ros2
