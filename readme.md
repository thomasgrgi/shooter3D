# Shooter 3D
3D shooter built with Ursina.

## Requirements
- Python
- Ursina (`pip install ursina`)

## How to Run
simply run the file main.py

## Controls
Move: WASD / arrow keys
Look / Aim: mouse (right click to aim)
Shoot: left click
Open shop: E
Start next wave: F
Open crate: C
- Pick up gun : Y
- Discard gun : N

## Gameplay
Waves are configured in waves_config.txt (loaded by WaveManager).
Enemies are implemented as class Enemy.
Player logic is in class Player and uses class Gun.
Gun config in gun_data.py
