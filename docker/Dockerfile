# ROS2 Jazzy desktop (includes RViz) + MuJoCo physics.
FROM osrf/ros:jazzy-desktop
ARG UID=1000
ARG GID=1000
RUN apt-get update && apt-get install -y --no-install-recommends python3-pip nano \
 && rm -rf /var/lib/apt/lists/*
# numpy stays below 2 because ROS2 Jazzy was built against numpy 1.x
RUN pip3 install --break-system-packages "mujoco==4.2.0" "numpy<2"
# Same user id as on your laptop, so files made in the container belong to you.
RUN (userdel -r ubuntu 2>/dev/null || true) \
 && (getent group $GID || groupadd -g $GID dev) \
 && useradd -m -u $UID -g $GID -s /bin/bash dev
USER dev
RUN echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc \
 && echo '[ -f ~/cubli_ros2/install/setup.bash ] && source ~/cubli_ros2/install/setup.bash' >> ~/.bashrc
WORKDIR /home/dev/cubli_ros2
