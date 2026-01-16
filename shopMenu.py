from ursina import *

# Some parameters
MAX_FIRERATE = 5 # shots per second (no 0)
FIRERATE_PERCENTAGE = 0.1 # increase 
FIRERATE_PRICE = 40

MAX_DAMAGE = 100
DAMAGE_INCREASE = 5
DAMAGE_PRICE = 50

MAX_SPEED = 10
SPEED_INCREASE = 1
SPEED_PRICE = 30

HEAL_PRICE = 20

# colors
C_RED = color.rgb(1, 0.5, 0.4)
C_GREEN = color.rgb(0.2, 0.8, 0.2) # if enough XP
C_GRAY = color.gray # if maxed
C_DARKGRAY = color.rgb(0.25,0.25,0.25) # exit

class ShopMenu(Entity):
    def __init__(self, player):
        super().__init__(parent=camera.ui, enabled=False)
        self.player = player
        self.bg = Entity(parent=self, model='quad', scale=(0.8, 0.8), color=color.black90)
        self.title = Text(parent=self, text="Shop", y=0.35, x=-0.25, scale=2)
        
        self.btn_damage = Button(parent=self, y=0.2, scale=(0.7, 0.07), color=color.gray, on_click=self.buy_damage)
        self.btn_speed = Button(parent=self, y=0.12, scale=(0.7, 0.07), color=color.gray, on_click=self.buy_speed)
        self.btn_heal = Button(parent=self, y=0.04, text=f"Full Heal - {HEAL_PRICE} XP", scale=(0.7, 0.07), color=color.gray, on_click=self.buy_heal)
        self.btn_firerate = Button(parent=self, y=-0.04, scale=(0.7, 0.07), color=color.gray, on_click=self.buy_firerate)
        self.close_button = Button(parent=self, text="Close", y=-0.12, scale=(0.7, 0.07), color=C_DARKGRAY, on_click=self.toggle)

        self.damageMaxed = False
        self.speedMaxed = False
        self.firerateMaxed = False

    def toggle(self):
        self.enabled = not self.enabled
        if self.enabled:
            self.update_buttons()
            mouse.locked = False
            application.pause()
        else:
            mouse.locked = True
            application.resume()

    def update_buttons(self):
        self.btn_damage.text = f"Damage +{DAMAGE_INCREASE} - {DAMAGE_PRICE} XP ({self.player.damage} / {MAX_DAMAGE})"
        self.btn_damage.color = C_GRAY if self.damageMaxed else (C_GREEN if self.player.xp >= DAMAGE_PRICE else C_RED)
        self.btn_speed.text = f"Speed +{SPEED_INCREASE} - {SPEED_PRICE} XP ({round(self.player.speed,1)} / {MAX_SPEED})"
        self.btn_speed.color = C_GRAY if self.speedMaxed else (C_GREEN if self.player.xp >= SPEED_PRICE else C_RED)
        self.btn_heal.color = C_GREEN if self.player.xp >= HEAL_PRICE else C_RED
        self.btn_firerate.text = f"Fire Rate +{int(FIRERATE_PERCENTAGE * 100)}% - {FIRERATE_PRICE} XP ({round(1/self.player.gun_cooldown, 2)} shots/s)"
        self.btn_firerate.color = C_GRAY if self.firerateMaxed else (C_GREEN if self.player.xp >= FIRERATE_PRICE else C_RED)
        self.player.xp_text.text = f'XP: {self.player.xp}'

    def buy_damage(self):
        if self.player.xp >= DAMAGE_PRICE and not self.damageMaxed:
            self.player.xp -= DAMAGE_PRICE
            self.player.damage += DAMAGE_INCREASE
        self.update_buttons()
        if self.player.damage >= MAX_DAMAGE:
            self.damageMaxed = True
            self.btn_damage.color = color.gray

    def buy_speed(self):
        if self.player.xp >= SPEED_PRICE and not self.speedMaxed:
            self.player.xp -= SPEED_PRICE
            self.player.speed += SPEED_INCREASE
            self.update_buttons()
            if self.player.speed >= MAX_SPEED:
                self.speedMaxed = True
                self.btn_speed.color = color.gray

    def buy_heal(self):
        if self.player.xp >= HEAL_PRICE:
            self.player.xp -= HEAL_PRICE
            self.player.hp = self.player.max_hp
            self.update_buttons()
            self.player.hp_text.text = f'HP: {int(self.player.hp)}'

    def buy_firerate(self):
        if self.player.xp >= 40 and not self.firerateMaxed:
            self.player.xp -= 40
            self.player.gun_cooldown = self.player.gun_cooldown * (1 - FIRERATE_PERCENTAGE) # max(1/MAX_FIRERATE, self.player.gun_cooldown * (1 - FIRERATE_PERCENTAGE))
            self.update_buttons()
            if self.player.gun_cooldown <= 1/MAX_FIRERATE:
                self.firerateMaxed = True
                self.btn_firerate.color = color.gray