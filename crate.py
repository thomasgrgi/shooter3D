from ursina import *
import random
import math
from gun_data import GUNS


class Crate(Entity):
    def __init__(self, positions, player):
        if not positions or len(positions) == 0:
            raise ValueError("At least one position must be provided for the crate.")
        
        self.positions = [Vec3(p) if not isinstance(p, Vec3) else p for p in positions]
        self.player = player
        self.current_position_idx = None
        self.interaction_distance = 2.0  # minimum interact dist
        self.interaction_cooldown = 0.0
        self.interaction_cooldown_duration = 1.0  # prevent spam (if 1 pos)
        
        # Gun preview
        self.preview_gun = None
        self.preview_gun_id = None
        self.preview_active = False
        self.preview_bob_time = 0
        
        # init spawn
        self._teleport_to_random()
        
    
        super().__init__(
            model='objects/props/crate.obj',
            texture='objects/props/crate.jpg',
            scale=(0.5, 1., 1.),
            color=color.gray,
            collider='box'
        )
        self.position = self.positions[self.current_position_idx]
    
    def _teleport_to_random(self):
        # Teleport to a random position, except the actual position (if possible)
        if len(self.positions) == 1:
            self.current_position_idx = 0
        else:
            available = [i for i in range(len(self.positions)) if i != self.current_position_idx]
            self.current_position_idx = random.choice(available)
    
    def update(self):
        if self.interaction_cooldown > 0:
            self.interaction_cooldown -= time.dt
        
        # check distance to player
        dist_to_player = distance(self.world_position, self.player.world_position)
        
        # Update gun preview if active
        if self.preview_active and self.preview_gun:
            # Float animation
            self.preview_bob_time += time.dt * 2
            offset_y = math.sin(self.preview_bob_time) * 0.1
            self.preview_gun.y = self.player.camera_pivot.y + offset_y
            
            # Rotate gun
            self.preview_gun.rotation_y += time.dt * 50
            
            # Check for player input
            if held_keys['y']:  # Pick up the gun
                self.player.gun.change_gun(self.preview_gun_id)
                self._destroy_preview()
                self.player.hint_text.text = 'Press C to open crate'
            elif held_keys['n']:  # Discard
                self._destroy_preview()
                self.player.hint_text.text = 'Press C to open crate'
        
        # show/hide interaction hint based on distance
        if dist_to_player < self.interaction_distance and not self.preview_active:
            # player is close enough to interact
            # check if player presses 'C'
            self.player.hint_text.enabled = True
            if held_keys['c'] and self.interaction_cooldown <= 0:
                self._on_interact()
                self.interaction_cooldown = self.interaction_cooldown_duration
        elif not self.preview_active:
            self.player.hint_text.enabled = False

    def _on_interact(self):
        # Choose random gun ID except current player gun
        available_guns = [gun_id for gun_id in GUNS.keys() if gun_id != self.player.gun.gun_id]
        if not available_guns:
            available_guns = list(GUNS.keys())  # fallback if only 1 gun exists
        
        gun_id = random.choice(available_guns)
        self.preview_gun_id = gun_id
        
        # Create gun preview floating in front of player
        gun_path = f'objects/guns/gun{gun_id}'
        self.preview_gun = Entity(
            model=f'{gun_path}.obj',
            texture=f'{gun_path}.jpg',
            model_material=f'{gun_path}.mtl',
            scale=GUNS[gun_id]['scale'],  # bigger for visibility
            position=self.player.position + self.player.forward * 2 + Vec3(0, 1, 0), # in front of player
            rotation=(0, 0, 0)
        )
        
        self.preview_active = True
        self.preview_bob_time = 0
        
        # Update hint text
        self.player.hint_text.text = 'Press Y to pick up | Press N to discard'
        self.player.hint_text.enabled = True
        
        # teleport crate to new position
        self._teleport_to_random()
        self.position = self.positions[self.current_position_idx]
        
    
    def _destroy_preview(self):
        """Destroy the gun preview."""
        if self.preview_gun:
            destroy(self.preview_gun)
            self.preview_gun = None
            self.preview_gun_id = None
            self.preview_active = False
            self.player.hint_text.enabled = False
