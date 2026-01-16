from ursina import *
import random
from direct.actor.Actor import Actor

reScale = 2.5 # taller hitbox

ENEMIES = [] # used by enemies to ignore eachother when raycast

"""
def align_actor_to_ground_by_bounds(actor, ground_z=0.0):
    # Get tight bounds in actor's coordinate space
    bounds = actor.getTightBounds()
    if not bounds:
        return
    min_pt, max_pt = bounds
    lowest_z = min_pt.z
    # Current actor Z (world) - adjust so lowest point sits at ground_z
    # If actor parented to render and ground_z in world coords:
    new_z = actor.getZ() - lowest_z + ground_z
    actor.setZ(new_z)
"""
class Enemy(Entity):
    def __init__(self, player, wave_manager, position, hp, speed, damage):
        super().__init__(
            position=position, 
            scale=(1., reScale, 1.),
            collider='box'
        )
        enemy_model = 'objects/enemies/' + ('zombie' if damage < 6 else ('alien' if damage < 11 else 'santa')) + '_' + ('walk' if speed < 1.1 else 'run') + '.glb'
        self.actor = Actor(enemy_model, {'run': enemy_model})
        self.actor.reparent_to(self)
        self.actor.set_hpr((180, 0, 0))
        self.actor.setY(-1 / reScale)

        actorScale = 0.01
        self.actor.set_scale(actorScale, actorScale / reScale, actorScale)
        self.actor.loop('run')
        self.player = player
        self.wave_manager = wave_manager
        self.max_hp = hp
        self.hp = hp
        self.speed = speed
        self.damage_value = damage
        
        self.health_bar = Entity(
            parent=self, 
            y=1.4 / reScale, 
            model='quad', 
            color=color.red, 
            scale=(1.5, 0.1 / reScale), 
            billboard=True # facing player
        )
        self.health_bg = Entity(parent=self.health_bar, model='quad', color=color.black, z=0.1, scale=1.1)
        
        # Health bar smooth anim
        self.health_bar_target_scale_x = 1.5
        self.health_bar_lerp_speed = 8.0

        self._hitbox_vis = None
        # self.toggle_hitbox()  # show hitbox by default

        try:
            self.death_sound = Audio('sounds/oof_dist.mp3', autoplay=False)
        except Exception:
            self.death_sound = None
        
        self.is_dead = False
        # death -> move down
        self.death_timer = 0
        self.death_duration = 0.3
        self.death_start_y = 0
        
        try:
            ENEMIES.append(self)
        except Exception:
            pass

    def update(self):
        # Smooth health bar animation
        self.health_bar.scale_x = lerp(self.health_bar.scale_x, self.health_bar_target_scale_x, min(1.0, time.dt * self.health_bar_lerp_speed))
        
        # Health bar update
        dist2 = distance(self.world_position, self.player.world_position)
        min_d, max_d = 2.0, 6.0
        t = clamp((dist2 - min_d) / (max_d - min_d), 0, 1)   # 0 at very close, 1 far
        self.health_bar.color = color.rgba(1,0,0, t)
        self.health_bg.color = color.rgba(0,0,0, t * 0.6)

        # Death animation
        if self.is_dead:
            self.death_timer += time.dt
            progress = min(self.death_timer / self.death_duration, 1.0)
            self.y = lerp(self.death_start_y, self.death_start_y - 2.3, progress)
            return

        # ---- MOVE ----
        dist = distance_xz(self.position, self.player.position)

        if dist > 1: # don't get too close
            # cast ray from enemy to player
            eye_pos = self.world_position + Vec3(0, 0.5, 0)
            to_player = self.player.world_position - eye_pos
            to_player_dist = to_player.length()
            if to_player_dist > 0:
                dir_to_player = to_player.normalized()
            else:
                dir_to_player = self.forward

            hit_info = raycast(eye_pos, dir_to_player, distance=to_player_dist, ignore=(self,self.player))

            visible = False
            if not hit_info.hit:
                visible = True
            else:
                # hit point close to player
                if False: # (hit_info.world_point - self.player.world_position).length() < 0.6:
                    visible = True

            if  visible:
                # face the player
                self.look_at_2d(self.player.position, 'y')
                self.position += self.forward * self.speed * time.dt
            else:
                # wandering
                ignore_list = [self, self.player]
                try:
                    for e in ENEMIES:
                        if e is not self:
                            ignore_list.append(e)
                except Exception:
                    pass
                ahead_hit = raycast(self.world_position + Vec3(0,0.5,0), self.forward, distance=0.6, ignore=tuple(ignore_list))
                if ahead_hit.hit:
                    self.rotation_y += random.uniform(-140, 140)
                else:
                    self.position += self.forward * self.speed * time.dt
        
        # attack
        if dist < 1.5:
            self.player.take_damage(self.damage_value * time.dt) # Continuous damage on contact

    def take_damage(self, amount):
        if self.is_dead:
            return
            
        self.hp -= amount
        self.health_bar_target_scale_x = (self.hp / self.max_hp) * 1.5
        self.blink(color.white)
        
        if self.hp <= 0:
            self.is_dead = True
            self.death_start_y = self.y
            self.player.add_xp(10) # 10 XP per kill
            self.wave_manager.enemy_killed()
            try:
                if self.death_sound:
                    self.death_sound.play()
            except Exception:
                pass
            # remove from global list
            try:
                if self in ENEMIES:
                    ENEMIES.remove(self)
            except Exception:
                pass
            # Destroy after 0.5s delay
            invoke(destroy, self, delay=0.5)

    def show_hitbox(self, enable=True, color_debug=color.rgba(255,0,0,40)):
        # remove existing
        if not enable:
            if self._hitbox_vis:
                destroy(self._hitbox_vis)
                self._hitbox_vis = None
            return

        # create if missing
        if not self._hitbox_vis:
            # make cube same size as collider
            self._hitbox_vis = Entity(parent=self,
                                      model='cube',
                                      color=color_debug,
                                      scale=Vec3(1,1,1),
                                      position=Vec3(0,0,0),
                                      double_sided=True)
            self._hitbox_vis.collider = None

    def toggle_hitbox(self, color_debug=color.rgba(255,0,0,40)):
        """Toggle hitbox visibility."""
        if self._hitbox_vis:
            self.show_hitbox(False)
        else:
            self.show_hitbox(True, color_debug)