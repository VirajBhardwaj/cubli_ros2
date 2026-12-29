# Cubli in ROS2

    ./run.sh                          # opens a terminal inside the container; run it again for more terminals
    colcon build --symlink-install    # once, and again after adding a new file or command
    source install/setup.bash
    ros2 launch cubli_sim sim.launch.py pose:=flat

The full path, stage by stage: https://claude.ai/artifact/E1k1icEVYtikHJpf9Z981b

| Folder | What it is | Who edits it |
|---|---|---|
| `src/cubli_control` | motors, tilt estimate, balancing. Empty files with TODOs | you |
| `src/cubli_sim` | physics (MuJoCo) that acts like the real IMU and motors | leave it |
| `src/cubli_description` | the 3D model: URDF for RViz, XML for physics | leave it |

Printed parts: "Self balancing cube (cubli)" by remrc, thingiverse.com/thing:6695891, CC BY-SA.
Motor torque, bolt weights, board weights and IMU noise are estimates.
