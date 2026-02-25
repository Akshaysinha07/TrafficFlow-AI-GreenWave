import os
import sys
import traci

# --------------------------------------------------
# 1. Ensure SUMO tools path is available
# --------------------------------------------------
if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("ERROR: Please declare environment variable 'SUMO_HOME'")

# --------------------------------------------------
# 2. Absolute path to SUMO config
# --------------------------------------------------
current_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(current_dir, "osm.sumocfg")

if not os.path.exists(config_path):
    sys.exit(f"ERROR: Config file not found at {config_path}")

# --------------------------------------------------
# 3. Start SUMO with GUI
# --------------------------------------------------
sumoCmd = ["sumo-gui", "-c", config_path, "--start"]
traci.start(sumoCmd)

print("✅ SUMO Simulation Started")

# --------------------------------------------------
# 4. Get All Traffic Lights
# --------------------------------------------------
traffic_lights = traci.trafficlight.getIDList()

if not traffic_lights:
    print("❌ No traffic lights found in this network.")
    traci.close()
    sys.exit()

print("🚦 Traffic Lights Found:", traffic_lights)

# --------------------------------------------------
# 5. Traffic Controller Class
# --------------------------------------------------
class TrafficController:

    def __init__(self, tl_id):
        self.tl_id = tl_id

    def get_vehicle_density(self):
        lanes = traci.trafficlight.getControlledLanes(self.tl_id)
        vehicle_count = 0

        for lane in lanes:
            vehicle_count += traci.lane.getLastStepVehicleNumber(lane)

        return vehicle_count

    def optimize_signal(self, vehicle_count):
        if vehicle_count > 20:
            traci.trafficlight.setPhaseDuration(self.tl_id, 50)
            print(f"🔴 {self.tl_id} | High Traffic → Extended Green")
        elif vehicle_count > 10:
            traci.trafficlight.setPhaseDuration(self.tl_id, 35)
            print(f"🟡 {self.tl_id} | Medium Traffic → Moderate Green")
        else:
            traci.trafficlight.setPhaseDuration(self.tl_id, 20)
            print(f"🟢 {self.tl_id} | Low Traffic → Normal Timing")

# --------------------------------------------------
# 6. Create Controllers for Each Traffic Light
# --------------------------------------------------
controllers = [TrafficController(tl_id) for tl_id in traffic_lights]

# --------------------------------------------------
# 7. Simulation Loop
# --------------------------------------------------
for step in range(2000):

    traci.simulationStep()

    # Every 20 steps update signals
    if step % 20 == 0:
        print(f"\n--- Step {step} ---")

        for controller in controllers:
            density = controller.get_vehicle_density()
            print(f"{controller.tl_id} | Vehicles:", density)
            controller.optimize_signal(density)

traci.close()
print("✅ Simulation Ended Cleanly")