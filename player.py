from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from enemy import Enemy, ENEMIES
from shopMenu import ShopMenu
from gun import Gun

class Player(FirstPersonController):
    def __init__(self, start_pos):
        super().__init__(position=start_pos)
        self.speed = 6
        self.max_hp = 100
        self.hp = self.max_hp
        self.damage = 20
        self.xp = 0
        self.wave_manager = None
        self.gun_cooldown = 0.5
        self.shop_menu = ShopMenu(self)
        
        self.gun = Gun(self)
        
        self.hp_text = Text(text=f'HP: {self.hp}', position=(-0.85, 0.45), scale=2, color=color.red)
        self.xp_text = Text(text=f'XP: {self.xp}', position=(-0.85, 0.38), scale=2, color=color.gold)
        self.wave_text = Text(text='Wave: 0', position=(0, 0.43), scale=2, origin=(0,0), color=color.white)
        self.crosshair = Entity(parent=camera.ui, model='quad', scale=0.005, color=color.green)
        self.enemies_text = Text(text=f'Remaining enemies: {len(ENEMIES)}', position=(0, 0.48), origin=(0,0), scale=2, color=color.white)
        self.hint_text = Text(text='Press C to open crate', position=(0, -0.4), origin=(0,0), scale=1, color=color.yellow, enabled=False)
        self.hint_text.enabled = False

        # flash red if hurt
        self.damage_flash = Entity(parent=camera.ui, model='quad', scale=2, color=color.rgba(1,0,0,0), enabled=True)
        self.damage_flash_alpha = 100 # /255
        self.damage_flash_duration = 0.5

        self.message_text = Text(text='', position=(0,0), origin=(0,0), scale=3, color=color.red, enabled=False)

        self._last_shake_time = -999.0
        self.shake_cooldown = 0.4
    
    def update(self):
        super().update()
        self.gun.update()

        try:
            self.enemies_text.text = f'Remaining enemies: {len(ENEMIES)}'
        except Exception:
            pass

        if held_keys['left mouse']:
            self.shoot()
    
    def setWaveManager(self, wave_manager):
        self.wave_manager = wave_manager


    def setWaveText(self, wave_number):
        self.wave_text.text = f'Wave: {wave_number}'

    def shoot(self):
        if not self.gun.entity.on_cooldown: # lock check
            self.gun.entity.on_cooldown = True # lock
            self.gun.entity.blink(color.yellow)
            invoke(setattr, self.gun.entity, 'on_cooldown', False, delay=self.gun_cooldown) # unlock after cooldown
            
            hit_info = raycast(camera.world_position, camera.forward, distance=50, ignore=(self,))
            if hit_info.hit:
                if isinstance(hit_info.entity, Enemy):
                    hit_info.entity.take_damage(self.damage)
                
                # hit dot
                e = Entity(model='sphere', color=color.yellow, scale=0.1, position=hit_info.world_point)
                destroy(e, delay=0.1)
            try:
                self.gun.on_shoot() # recoil & audio
            except Exception:
                pass

    def take_damage(self, amount): # ouch
        self.hp -= amount
        self.hp_text.text = f'HP: {int(self.hp)}'
        self.shake_camera()
        # red flash
        try:
            a = max(0.0, min(1.0, self.damage_flash_alpha / 255.0))
            self.damage_flash.color = color.rgba(1, 0, 0, a)
            try:
                self.damage_flash.animate_color(color.rgba(1,0,0,0), duration=self.damage_flash_duration)
            except Exception:
                # fallback
                invoke(setattr, self.damage_flash, 'color', color.rgba(1,0,0,0), delay=self.damage_flash_duration)
        except Exception:
            pass
        if self.hp <= 0:
            self.die()

    def add_xp(self, amount):
        self.xp += amount
        self.xp_text.text = f'XP: {self.xp}'

    def shake_camera(self):
        now = time.time()
        if now - self._last_shake_time >= self.shake_cooldown:
            camera.shake(duration=0.4, magnitude=1)
            self._last_shake_time = now

    def die(self):
        self.message_text.text = "GAME OVER"
        self.message_text.enabled = True
        application.pause()
        mouse.locked = False

    def input(self, key):
        if key == 'e':
            self.shop_menu.toggle()
        if key == 'f':
            self.wave_manager.start_next_wave()