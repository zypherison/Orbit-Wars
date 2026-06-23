import math

def is_path_safe(x1, y1, x2, y2, sun_x=50.0, sun_y=50.0, sun_radius=10.0, safety_margin=1.5):
    """
    Check if the straight line path from (x1, y1) to (x2, y2) crosses
    too close to the central sun.
    
    We use vector projection to find the point on the segment closest to the sun center,
    and then compute the distance.
    """
    # Segment vector P1 -> P2
    vx = x2 - x1
    vy = y2 - y1
    
    # Vector from P1 to Sun center
    wx = sun_x - x1
    wy = sun_y - y1
    
    # Square length of the segment
    segment_len_sq = vx * vx + vy * vy
    if segment_len_sq == 0:
        return True
        
    # Project Sun position onto the segment to find closest point factor t
    t = (wx * vx + wy * vy) / segment_len_sq
    
    # Clamp t to [0, 1] to restrict to segment bounds
    t = max(0.0, min(1.0, t))
    
    # Coordinates of closest point on segment
    cx = x1 + t * vx
    cy = y1 + t * vy
    
    # Distance from closest point to sun center
    dist_to_sun = math.hypot(sun_x - cx, sun_y - cy)
    
    # Path is safe if distance is greater than sun radius + margin
    return dist_to_sun >= (sun_radius + safety_margin)

def agent(obs, config):
    """
    Solar Conquest Heuristic Agent.
    
    Features:
    1. Vector-based sun avoidance to prevent fleet vaporizations.
    2. Intelligent scoring heuristic: balances target distance, ship garrison, and production rate.
    3. Self-reinforcement: sends defense ships to friendly under-defended planets.
    """
    my_player_id = obs.player
    planets = obs.planets
    
    # Index representations for planet: [id, owner, x, y, radius, ships, production]
    my_planets = [p for p in planets if p[1] == my_player_id]
    all_planets = planets
    
    moves = []
    
    # For each planet we control, consider possible launches
    for my_p in my_planets:
        my_id, _, my_x, my_y, _, my_ships, _ = my_p
        
        # Only launch fleets if we have enough garrison to defend our own planet
        if my_ships > 15:
            best_target_id = None
            best_score = -float("inf")
            target_type = None  # "attack" or "reinforce"
            best_target_coords = None
            
            for target_p in all_planets:
                t_id, t_owner, t_x, t_y, _, t_ships, t_prod = target_p
                
                # Do not launch a fleet to the exact same planet
                if t_id == my_id:
                    continue
                
                # Check path safety relative to the central sun
                if not is_path_safe(my_x, my_y, t_x, t_y):
                    continue
                
                dist = math.hypot(t_x - my_x, t_y - my_y)
                if dist == 0:
                    continue
                
                # Calculate scoring based on target owner
                if t_owner == my_player_id:
                    # FRIENDLY REINFORCEMENT
                    # Higher priority if friendly planet has very few ships (< 10)
                    if t_ships < 10:
                        score = (10.0 - t_ships) / dist
                        if score > best_score:
                            best_score = score
                            best_target_id = t_id
                            target_type = "reinforce"
                            best_target_coords = (t_x, t_y)
                else:
                    # ENEMY OR NEUTRAL ATTACK
                    # Prefer high production, low ships, and closer distance
                    # Neutral planets have t_owner == -1
                    ownership_factor = 1.2 if t_owner == -1 else 1.0
                    
                    score = ((t_prod * 8.0) - t_ships) / dist * ownership_factor
                    if score > best_score:
                        best_score = score
                        best_target_id = t_id
                        target_type = "attack"
                        best_target_coords = (t_x, t_y)
            
            # Execute move if a valid target is selected
            if best_target_id is not None:
                t_x, t_y = best_target_coords
                angle = math.atan2(t_y - my_y, t_x - my_x)
                
                # Fleet sizing strategy
                if target_type == "reinforce":
                    # Send a modest support group (e.g. 30% of surplus)
                    num_to_send = int((my_ships - 15) * 0.3)
                else:
                    # Send a stronger attack force (e.g. 60% of surplus)
                    num_to_send = int((my_ships - 15) * 0.6)
                
                if num_to_send > 0:
                    moves.append([my_id, angle, num_to_send])
                    
    return moves
