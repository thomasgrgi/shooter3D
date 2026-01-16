from ursina import *
from player import Player
from waveManager import WaveManager
from crate import Crate
from mainMenu import MainMenu
from ursina import Sky

app = Ursina()

# CONFIG
window.title = "Shooter 3D"
window.borderless = False
window.exit_button.visible = False

# map_scale multiplies size of each tile
map_scale = 3.0 
# TEXTURES
wall_texture = 'textures/wall.png'
floor_texture = 'textures/floor.jpg'


def load_map(map_file):
    spawn_pos = (0,0,0)
    enemy_spawns = []
    crate_positions = []
    
    try:
        with open(map_file, 'r') as f:
            lines = f.readlines()
            
        for z, line in enumerate(lines):
            for x, char in enumerate(line):
                px = x * map_scale
                pz = z * map_scale
                if char == 'W':
                    Entity(model='cube', texture=wall_texture, position=(px, 1, pz), scale=(map_scale, 3, map_scale), collider='box', color=color.gray)
                elif char == ' ':
                    Entity(model='plane', texture=floor_texture, position=(px, 0, pz), scale=(map_scale, 1, map_scale), collider='box')
                    # Ceiling
                    # Entity(model='plane', position=(px, 2.5, pz), rotation=(180,0,0), color=color.black, scale=(map_scale, 1, map_scale))
                elif char == 'P':
                    spawn_pos = (px, 1, pz)
                    Entity(model='plane', texture=floor_texture, position=(px, 0, pz), scale=(map_scale, 1, map_scale), collider='box')
                elif char == 'S':
                    enemy_spawns.append((px, 1, pz))
                    Entity(model='plane', texture=floor_texture, position=(px, 0, pz), scale=(map_scale, 1, map_scale), collider='box')
                elif char == 'C':
                    crate_positions.append((px, 0.6, pz))
                    Entity(model='plane', texture=floor_texture, position=(px, 0, pz), scale=(map_scale, 1, map_scale), collider='box')

    except FileNotFoundError:
        print("[WARNING] level_map.txt not found")
        # emergency map
        Entity(model='plane', scale=20 * map_scale, texture='grass', collider='box')
        spawn_pos = (0 * map_scale, 1, 0 * map_scale)
        enemy_spawns = [(5 * map_scale, 1, 5 * map_scale)]
        crate_positions = [(2 * map_scale, 0.5, 2 * map_scale)]

    return spawn_pos, enemy_spawns, crate_positions


player = None
wave_manager = None
player_spawn = (0,0,0)

def start_game(map_file='maps/debug.txt'):
    global player, wave_manager, player_spawn
    
    player_spawn, enemy_spawns, crate_positions = load_map(map_file)
    player = Player(start_pos=player_spawn)
    print("\n\n" + str(crate_positions) + "\n\n")

    wave_manager = WaveManager(player)
    player.setWaveManager(wave_manager)

    crate = Crate(crate_positions, player)

    Sky(texture='textures/darksky2.jpg')

    wave_manager.spawn_points = enemy_spawns
    wave_manager.start_next_wave()

    

def update():
    if wave_manager:
        wave_manager.update()
    # Respawn if fall
    if player:
        if player.y < -10:
            player.position = player_spawn
            player.take_damage(10)

main_menu = MainMenu(start_game)

app.run()