"""Gun configuration data."""
from ursina import Vec3

# COORDINATES :
# (Horizontal right, Vertical up, Depth forward)
# ROTATION
# (Pitch up/down, Yaw left/right, Roll tilt)

GUNS = {
    0: {
        'gun_base_pos': Vec3(0.6, -0.55, 1.0),
        'gun_aim_pos': Vec3(0.0, -0.41, 0.0),
        'gun_base_rot': Vec3(-5, -10, 0),
        'gun_aim_rot': Vec3(0, 0, 0),
        'scale': 0.5
    },
    1: {
        'gun_base_pos': Vec3(0.55, -0.4, 1.0),
        'gun_aim_pos': Vec3(-0.14, -0.35, 0.0),
        'gun_base_rot': Vec3(-5, -10, 0),
        'gun_aim_rot': Vec3(0, 0, 0),
        'scale': 0.5
    },
    2: {
        'gun_base_pos': Vec3(0.6, -0.37, 1.0),
        'gun_aim_pos': Vec3(0.0, -0.28, 0.0),
        'gun_base_rot': Vec3(-2, -5, 0),
        'gun_aim_rot': Vec3(0, 0, 0),
        'scale': 1.
    },
    3: {
        'gun_base_pos': Vec3(0.6, -0.35, 1.0),
        'gun_aim_pos': Vec3(0.0, -0.35, 0.0),
        'gun_base_rot': Vec3(-26, -5, 0),
        'gun_aim_rot': Vec3(0, 90, 0),
        'scale': 0.2
    },
}

DEFAULT_GUN = 2