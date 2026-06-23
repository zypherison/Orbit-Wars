import time
from flask import Flask, render_template, redirect, url_for
from kaggle_environments import make
from agent import agent as starter_agent

app = Flask(__name__)

latest_replay = None
latest_results = None

@app.route("/")
def index():
    return render_template("index.html", results=latest_results)

@app.route("/run")
def run_simulation():
    global latest_replay, latest_results
    env = make("orbit_wars", debug=True)
    
    start_time = time.time()
    steps = env.run([starter_agent, "random"])
    duration = time.time() - start_time
    
    final_step = steps[-1]
    p0, p1 = final_step[0], final_step[1]
    obs = p0.observation
    planets, fleets = obs.planets, obs.fleets
    
    p0_planets = [p for p in planets if p[1] == 0]
    p0_ships = sum(p[5] for p in p0_planets) + sum(f[6] for f in fleets if f[1] == 0)
    p1_planets = [p for p in planets if p[1] == 1]
    p1_ships = sum(p[5] for p in p1_planets) + sum(f[6] for f in fleets if f[1] == 1)
    
    latest_results = {
        "duration": round(duration, 3),
        "steps": len(steps),
        "p0_status": p0.status,
        "p0_reward": p0.reward,
        "p0_planets": len(p0_planets),
        "p0_ships": p0_ships,
        "p1_status": p1.status,
        "p1_reward": p1.reward,
        "p1_planets": len(p1_planets),
        "p1_ships": p1_ships,
        "neutral_planets": len([p for p in planets if p[1] == -1])
    }
    
    latest_replay = env.render(mode="html", width=800, height=600)
    return redirect(url_for("index"))

@app.route("/replay")
def replay():
    global latest_replay
    if latest_replay is None:
        return "No simulation has been run yet.", 404
    return latest_replay

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
