from ursina import *
import random
from enemy import Enemy

class WaveManager:
    def __init__(self, player):
        self.player = player
        self.waves = []
        self.current_wave_index = -1
        self.enemies_remaining = 0
        self.spawn_points = []
        self.is_spawning = False # currently spawning enemies
        self.wave_data = {}
        self.nextWave_ready = True # ready to start next wave
        
        self.load_waves()

    def load_waves(self):
        # Format : WaveID, Count, SpawnRate, HP, Speed, Damage
        try:
            with open('waves_config.txt', 'r') as f:
                lines = f.readlines()
                for line in lines:
                    if line.startswith('#') or not line.strip(): continue
                    parts = line.strip().split(',')
                    self.waves.append({
                        'count': int(parts[1]),
                        'rate': float(parts[2]),
                        'hp': int(parts[3]),
                        'speed': float(parts[4]),
                        'dmg': float(parts[5])
                    })
        except FileNotFoundError:
            print("ERROR: waves_config.txt can't be found. Using default config.")
            self.waves.append({'count': 3, 'rate': 2.0, 'hp': 50, 'speed': 3.0, 'dmg': 10})

    def start_next_wave(self):
        if self.nextWave_ready: # lock check
            # print("NEW WAVE")
            self.nextWave_ready = False # lock
            self.player.message_text.enabled = False # hide the "press F ..." message
            self.current_wave_index += 1
            if self.current_wave_index < len(self.waves):
                self.wave_data = self.waves[self.current_wave_index]
                self.enemies_remaining = self.wave_data['count']
                self.player.wave_text.text = f"Wave: {self.current_wave_index + 1}" # start from 0
                self.is_spawning = True
                self.enemies_spawned_so_far = 0
                self.spawn_timer = 0
            else:
                self.player.message_text.text = "Congratulations, you won !!!!"
                self.player.message_text.enabled = True
                application.pause()
                mouse.locked = False
        else:
            print("Wave already in progress.")

    def update(self):
        if not self.is_spawning:
            if len([e for e in scene.entities if isinstance(e, Enemy)]) == 0 and self.current_wave_index >= 0:
                # All enemies are dead
                if self.enemies_remaining == 0:
                    self.nextWave_ready = True
                    self.player.message_text.text = "Press F for next wave"
                    self.player.message_text.enabled = True
            return

        # spawn logic
        self.spawn_timer += time.dt
        if self.spawn_timer >= self.wave_data['rate']:
            self.spawn_enemy()
            self.spawn_timer = 0
            self.enemies_spawned_so_far += 1
            if self.enemies_spawned_so_far >= self.wave_data['count']:
                self.is_spawning = False

    def spawn_enemy(self):
        if not self.spawn_points: return
        pos = random.choice(self.spawn_points)
        Enemy(player=self.player, wave_manager=self, position=pos, hp=self.wave_data['hp'], speed=self.wave_data['speed'], damage=self.wave_data['dmg'])

    def enemy_killed(self):
        # used from enemy.py to notify wave manager
        self.enemies_remaining -= 1