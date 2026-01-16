from ursina import *
import math
import random
from gun_data import GUNS, DEFAULT_GUN

class Gun:
    def __init__(self, owner, gun_id=DEFAULT_GUN):
        self.owner = owner
        self.gun_id = gun_id
        
        # gun config from file
        gun_config = GUNS[gun_id]
        
        # file paths
        gun_path = f'objects/guns/gun{gun_id}'
        model_path = f'{gun_path}.obj'
        texture_path = f'{gun_path}.jpg'
        mtl_path = f'{gun_path}.mtl'
        
        self.entity = Entity(
            parent=camera.ui,
            model=model_path,
            texture=texture_path,
            model_material=mtl_path,
            scale=gun_config['scale'],
            color=color.gray,
            on_cooldown=False
        )

        # POSITIONS
        self.gun_base_pos = Vec3(gun_config['gun_base_pos'])
        self.gun_aim_pos = Vec3(gun_config['gun_aim_pos'])
        self.gun_target_pos = Vec3(self.entity.position)
        self.gun_current_pos = Vec3(self.entity.position)

        # ROTATIONS (deg)
        self.gun_base_rot = Vec3(gun_config['gun_base_rot'])
        self.gun_aim_rot = Vec3(gun_config['gun_aim_rot'])
        self.gun_target_rot = Vec3(self.entity.rotation)
        self.gun_current_rot = Vec3(self.entity.rotation)

        # SWAY
        self.gun_sway_amount = 0.2   # how much the gun moves opposite to mouse
        self.gun_rot_sway_amount = 10.0
        self.gun_return_speed = 10.0  # how fast gun returns to target

        # RECOIL
        self.recoil_current_pos = Vec3(0,0,0)
        self.recoil_current_rot = Vec3(0,0,0)
        self.recoil_strength_pos = Vec3(0.0, 0.06, -0.04)  # y up, z back
        self.recoil_strength_rot = Vec3(-12.0, 0.0, 0.0)    # pitch up
        self.recoil_recover_speed = 8.0

        # BOB
        self.walk_bob_freq = 8.0
        self.walk_bob_amount = Vec3(0.02, 0.03, 0)

        try:
            self._camera_original_fov = camera.fov
        except Exception:
            self._camera_original_fov = 90
        self._camera_aim_fov = self._camera_original_fov * 0.75
        self._camera_fov_speed = 6.0
        
        # SHOOT SOUND
        try:
            self.shoot_sound = Audio(f'sounds/gunshot{gun_id}.mp3', autoplay=False)
        except Exception:
            self.shoot_sound = None

    def update(self):
        if held_keys['right mouse']:
            self.gun_target_pos = self.gun_aim_pos
            self.gun_target_rot = self.gun_aim_rot
        else:
            self.gun_target_pos = self.gun_base_pos
            self.gun_target_rot = self.gun_base_rot

        # read mouse movement
        mv = Vec2(0, 0)
        if hasattr(mouse, 'velocity'):
            mv = mouse.velocity
        elif hasattr(mouse, 'delta'):
            mv = mouse.delta

        # sway --> opposite to mouse movement
        sway_offset = Vec3(-mv.x * self.gun_sway_amount, -mv.y * self.gun_sway_amount, 0)

        # walking bob
        move_input = Vec2((held_keys['d'] or held_keys['right arrow']) - (held_keys['a'] or held_keys['left arrow']),
                          (held_keys['w'] or held_keys['up arrow']) - (held_keys['s'] or held_keys['down arrow']))
        move_strength = clamp(move_input.length(), 0, 1)
        t = time.time()
        bob_x = math.sin(t * self.walk_bob_freq) * self.walk_bob_amount.x * move_strength
        bob_y = abs(math.cos(t * self.walk_bob_freq)) * self.walk_bob_amount.y * move_strength
        bob_offset = Vec3(bob_x, bob_y, 0)

        #            target +               sway +           bob +             recoil
        desired_pos = self.gun_target_pos + sway_offset + bob_offset + self.recoil_current_pos

        # smooth to target pos
        self.gun_current_pos = lerp(self.gun_current_pos, desired_pos, min(1.0, time.dt * self.gun_return_speed))
        self.entity.position = self.gun_current_pos

        # ROTATION
        rot_sway = Vec3(mv.y * self.gun_rot_sway_amount, -mv.x * self.gun_rot_sway_amount, 0)
        walk_rot_bob = Vec3(-math.sin(t * self.walk_bob_freq) * self.walk_bob_amount.y * move_strength * 6.0,
                            0,
                            math.sin(t * self.walk_bob_freq) * self.walk_bob_amount.x * move_strength * 8.0)
        desired_rot = self.gun_target_rot + rot_sway + walk_rot_bob + self.recoil_current_rot
        self.gun_current_rot = lerp(self.gun_current_rot, desired_rot, min(1.0, time.dt * (self.gun_return_speed * 0.8)))
        self.entity.rotation = self.gun_current_rot

        # decay recoil over time
        self.recoil_current_pos = lerp(self.recoil_current_pos, Vec3(0,0,0), min(1.0, time.dt * self.recoil_recover_speed))
        self.recoil_current_rot = lerp(self.recoil_current_rot, Vec3(0,0,0), min(1.0, time.dt * self.recoil_recover_speed))

        # smooth FOV
        is_aiming = held_keys['right mouse']
        target_fov = self._camera_aim_fov if is_aiming else self._camera_original_fov
        try:
            camera.fov = lerp(camera.fov, target_fov, min(1.0, time.dt * self._camera_fov_speed))
        except Exception:
            pass

    def on_shoot(self):
        # recoil
        self.recoil_current_pos += self.recoil_strength_pos
        self.recoil_current_rot += self.recoil_strength_rot
        
        # sound
        try:
            if self.shoot_sound:
                self.shoot_sound.pitch = random.uniform(0.9, 1.1)
                self.shoot_sound.play()
        except Exception:
            pass

    def change_gun(self, gun_id):
        if gun_id not in GUNS:
            print(f"Warning: gun ID {gun_id} not found in GUNS")
            return
        
        if gun_id == self.gun_id:
            print(f"Already using gun {gun_id}")
            return
        
        # Update gun ID
        self.gun_id = gun_id
        
        # Load new gun config
        gun_config = GUNS[gun_id]
        
        # file paths
        gun_path = f'objects/guns/gun{gun_id}'
        model_path = f'{gun_path}.obj'
        texture_path = f'{gun_path}.jpg'
        mtl_path = f'{gun_path}.mtl'
        
        # Update model, texture, and material
        self.entity.model = model_path
        self.entity.texture = texture_path
        self.entity.model_material = mtl_path
        
        # Update positions, rotations and size
        self.gun_base_pos = Vec3(gun_config['gun_base_pos'])
        self.gun_aim_pos = Vec3(gun_config['gun_aim_pos'])
        self.gun_base_rot = Vec3(gun_config['gun_base_rot'])
        self.gun_aim_rot = Vec3(gun_config['gun_aim_rot'])
        self.entity.scale = gun_config['scale']
        
        # Reset to base position/rotation
        self.gun_target_pos = Vec3(self.gun_base_pos)
        self.gun_target_rot = Vec3(self.gun_base_rot)

        # update sound
        try:
            self.shoot_sound = Audio(f'sounds/gunshot{gun_id}.mp3', autoplay=False)
        except Exception:
            self.shoot_sound = None
        
        print(f"Changed gun to: gun{gun_id}")

