from ursina import *
import os

mapFile = 'maps/house.txt'

class MainMenu(Entity):
    def __init__(self, start_game_callback):
        try:
            Audio('sounds/bo2_music.mp3', loop=True, autoplay=True, volume=4.)
        except Exception as e:
            print(f"Can't play music :'( \n (error:  {e})")
        super().__init__(parent=camera.ui)
        try:
            self.bg = Entity(parent=camera.ui, model='quad', texture='textures/background.jpg', scale=(1.8, 1), z=0.5)
        except Exception:
            self.bg = None
        self.start_game_callback = start_game_callback

        # read maps in map folder
        self.map_files = []
        maps_path = 'maps'
        for file in os.listdir(maps_path):
            if file.endswith('.txt'):
                self.map_files.append(os.path.join(maps_path, file))
        self.current_map_index = 0

        # First menu
        self.firstMenu = Entity(parent=self)
        self.title = Text("Shooter 3D", parent=self.firstMenu, scale=3, y=0.3, x=-0.4, origin=(0,0))
        self.play_button = Button(text='Play', parent=self.firstMenu, color=color.azure, scale=(.25, .08), y=0.1, x=-0.4, on_click=self.play)
        self.settings_button = Button(text='Select Map', parent=self.firstMenu, color=color.azure, scale=(.25, .08), y=0, x=-0.4, on_click=self.toggle_map_selector)
        self.quit_button = Button(text='Quit', parent=self.firstMenu, color=color.azure, scale=(.25, .08), y=-0.1, x=-0.4, on_click=application.quit)

        # Map selector
        self.mapSelector = Entity(parent=self, enabled=False)
        self.map_title = Text("Select Map", parent=self.mapSelector, scale=2, y=0.3, x=-0.4, origin=(0,0))
        self.map_name = Text(self.map_files[self.current_map_index], parent=self.mapSelector, scale=1, y=0.1, x=-0.4, origin=(0,0))
        self.next_button = Button(text='Next Map', parent=self.mapSelector, color=color.azure, scale=(.25, .08), y=-0.3, x=-0.6, on_click=lambda: self.next_map(1))
        self.previous_button = Button(text='Previous Map', parent=self.mapSelector, color=color.azure, scale=(.25, .08), y=-0.3, x=-0.2, on_click=lambda: self.next_map(-1))
        self.back_button = Button(text='Back', parent=self.mapSelector, color=color.gray, scale=(.25, .08), y=-0.4, x=-0.4, on_click=self.toggle_map_selector)

    
    def play(self):
        self.enabled = False
        # hide background image when starting the game
        if getattr(self, 'bg', None):
            self.bg.enabled = False
        self.start_game_callback(mapFile)

    def toggle_map_selector(self):
        self.mapSelector.enabled = not self.mapSelector.enabled
        self.firstMenu.enabled = not self.mapSelector.enabled

    def next_map(self, direction):
        self.current_map_index = (self.current_map_index + direction) % len(self.map_files)
        global mapFile
        mapFile = self.map_files[self.current_map_index]
        self.map_name.text = self.map_files[self.current_map_index]
