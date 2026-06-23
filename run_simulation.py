import sys
import time
from kaggle_environments import make
from agent import agent as starter_agent

def main():
    print("="*60)
    print("           SOLAR CONQUEST: ORBIT WARS AI SIMULATOR")
    print("="*60)
    print("Initializing environment...")
    
    # Initialize the Orbit Wars environment
    env = make("orbit_wars", debug=True)
    
    print("Running simulation match: Heuristic Agent vs. Random Agent...")
    start_time = time.time()
    
    # Run the simulation
    steps = env.run([starter_agent, "random"])
    
    duration = time.time() - start_time
    
    # Extract final states and observations
    final_step = steps[-1]
    player_0_status = final_step[0]
    player_1_status = final_step[1]
    
    final_obs = player_0_status.observation
    planets = final_obs.planets
    fleets = final_obs.fleets
    
    # Compute stats for Player 0 (Our Heuristic Agent)
    p0_planets = [p for p in planets if p[1] == 0]
    p0_planet_ships = sum(p[5] for p in p0_planets)
    p0_fleet_ships = sum(f[6] for f in fleets if f[1] == 0)
    p0_total_ships = p0_planet_ships + p0_fleet_ships
    
    # Compute stats for Player 1 (Random Agent)
    p1_planets = [p for p in planets if p[1] == 1]
    p1_planet_ships = sum(p[5] for p in p1_planets)
    p1_fleet_ships = sum(f[6] for f in fleets if f[1] == 1)
    p1_total_ships = p1_planet_ships + p1_fleet_ships
    
    # Compute neutral planets
    neutral_planets = [p for p in planets if p[1] == -1]
    
    print(f"Match completed in {duration:.3f} seconds across {len(steps)} steps.")
    print("\n" + "="*50)
    print("                   FINAL STANDINGS")
    print("="*50)
    print(f"PLAYER 0 (Heuristic Agent):")
    print(f"  - Status:       {player_0_status.status}")
    print(f"  - Reward:       {player_0_status.reward}")
    print(f"  - Planets Owned: {len(p0_planets)}")
    print(f"  - Ships Owned:  {p0_total_ships} ({p0_planet_ships} on planets, {p0_fleet_ships} in flight)")
    print("-"*50)
    print(f"PLAYER 1 (Random Agent):")
    print(f"  - Status:       {player_1_status.status}")
    print(f"  - Reward:       {player_1_status.reward}")
    print(f"  - Planets Owned: {len(p1_planets)}")
    print(f"  - Ships Owned:  {p1_total_ships} ({p1_planet_ships} on planets, {p1_fleet_ships} in flight)")
    print("-"*50)
    print(f"NEUTRAL PLANETS:  {len(neutral_planets)}")
    print("="*50)
    
    # Write the visual visualizer to replay.html
    html_output = env.render(mode="html", width=800, height=600)
    replay_filename = "replay.html"
    with open(replay_filename, "w") as f:
        f.write(html_output)
        
    print(f"\nReplay generated: '{replay_filename}'")
    print("Open this file in your web browser to watch the orbital animation!")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
