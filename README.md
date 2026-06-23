# Solar Conquest: Orbit Wars AI

This project is a personal study space for exploring, designing, and optimizing intelligent heuristic-based agents that compete in a gravity-simulated orbital planet-conquest game. 

The goal of the game is to control as many planets and ships as possible in a continuous 2D space.

---

## Game Rules & Environment

1. **Space & Time:** 
   - The game board is a **100 × 100** continuous 2D grid.
   - Matches are turn-based simulations running up to several hundred steps.
2. **The Sun (Central Hazard):**
   - The central sun is located at coordinates **(50, 50)** and has a radius of **10.0 units**.
   - Any fleets launched that pass through the sun's radius are instantly vaporized.
3. **Planets:**
   - Planets orbit the central sun at different distances and angular velocities.
   - Each planet is represented as `[id, owner, x, y, radius, ships, production]`.
   - Planets produce new ships each turn proportional to their size/production rate.
4. **Fleets:**
   - Players launch fleets between planets.
   - A fleet travels in a straight line from origin to target.
   - Upon arrival at an enemy or neutral planet, the fleet engages in combat. If the fleet size exceeds the planet's garrison, the planet is captured.

---

## Heuristics & Mathematical Foundations

This agent uses simple geometric and physical reasoning to outmaneuver opponents.

### 1. Vector-Based Obstacle (Sun) Avoidance
To prevent fleets from crossing the sun, we calculate the shortest distance from the sun's center $S(50, 50)$ to the straight line segment connecting origin planet $P_1(x_1, y_1)$ and target planet $P_2(x_2, y_2)$.

We define vectors:
- $\vec{v} = P_2 - P_1 = (x_2 - x_1, y_2 - y_1)$ (direction vector of flight)
- $\vec{w} = S - P_1 = (50 - x_1, 50 - y_1)$ (vector from origin to sun)

The projection factor $t$ of the sun's position onto the line segment is:
$$t = \frac{\vec{w} \cdot \vec{v}}{\|\vec{v}\|^2}$$

We clamp $t$ to $[0, 1]$ to restrict the calculation to the finite segment between the two planets. The closest point $C$ on the segment is:
$$C = P_1 + t\vec{v}$$

The minimum distance $d$ from the segment to the sun's center is the Euclidean distance from $S$ to $C$:
$$d = \sqrt{(50 - C_x)^2 + (50 - C_y)^2}$$

If $d < 10.0 + \text{margin}$, the path is marked **unsafe** and discarded.

### 2. Intelligent Target Scoring
Rather than attacking the nearest planet indiscriminately, we score potential targets using:
- **Distance:** $d = \sqrt{(t_x - m_x)^2 + (t_y - m_y)^2}$ (closer targets receive higher priority).
- **Garrison Size:** Targets with fewer defending ships are preferred.
- **Ownership Multiplier:** Neutral planets are preferred early on, while enemy planets are targeted to reduce their production.

### 3. Defensive Reinforcements
If an owned planet is low on ships (under-defended) and a neighboring friendly planet has a surplus, the neighbor launches a fleet to reinforce the planet's defense.

---

## Project Structure

- `agent.py`: Contains the heuristic-based agent logic.
- `run_simulation.py`: Setup script to execute a match offline, print standings, and write the visual visualizer to `replay.html`.
- `requirements.txt`: Project dependencies.

---

## Setup & Running

1. Initialize your python virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Run a simulation match:
   ```bash
   python run_simulation.py
   ```
3. Open `replay.html` in any web browser to watch the animated playback of the game.
