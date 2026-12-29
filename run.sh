#!/usr/bin/env bash
# First terminal: builds the image if needed and starts the container.
# Every other terminal: run it again and you land inside the same container.
set -e
cd "$(dirname "$(readlink -f "$0")")"

if [ -n "$(docker ps -q -f name='^cubli$')" ]; then
  exec docker exec -it cubli bash
fi

docker build -t cubli-humble --build-arg UID="$(id -u)" --build-arg GID="$(id -g)" docker

# Let windows from the container (RViz) open on your screen.
if command -v xhost >/dev/null; then xhost +local: >/dev/null
else echo "xhost is missing, so RViz may not open. Fix: sudo pacman -S xorg-xhost"; fi

GPU=()
[ -d /dev/dri ] && GPU+=(--device /dev/dri)
for g in video render; do
  id="$(getent group $g | cut -d: -f3)"; [ -n "$id" ] && GPU+=(--group-add "$id")
done

# ROS_DOMAIN_ID keeps this project's topics apart from your other robots.
exec docker run -it --rm --name cubli --network host --ipc host \
  -e DISPLAY -e QT_QPA_PLATFORM=xcb -e ROS_DOMAIN_ID=42 \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v "$PWD":/home/dev/cubli_ros2 \
  "${GPU[@]}" cubli-humble bash
