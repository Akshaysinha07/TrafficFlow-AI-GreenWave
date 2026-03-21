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
# 2. Config Path
# --------------------------------------------------
current_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(current_dir, "osm.sumocfg")

if not os.path.exists(config_path):
    sys.exit(f"ERROR: Config file not found at {config_path}")

# --------------------------------------------------
# 3. Mode Selection
# --------------------------------------------------
MODE = "adaptive"      # change to "static" for baseline

# --------------------------------------------------
# 4. Start SUMO (Headless for benchmarking)
# --------------------------------------------------
sumoCmd = ["sumo", "-c", config_path]
traci.start(sumoCmd)

print("✅ SUMO Simulation Started")

# --------------------------------------------------
# 5. Get Traffic Lights
# --------------------------------------------------
traffic_lights = traci.trafficlight.getIDList()

if not traffic_lights:
    print("❌ No traffic lights found in this network.")
    traci.close()
    sys.exit()

print("🚦 Traffic Lights Found:", traffic_lights)
print(f"\n🚦 Running in {MODE.upper()} mode...\n")

# --------------------------------------------------
# 6. Traffic Controller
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
            duration = 50
        elif vehicle_count > 10:
            duration = 35
        else:
            duration = 20

        traci.trafficlight.setPhaseDuration(self.tl_id, duration)


controllers = [TrafficController(tl) for tl in traffic_lights]

# --------------------------------------------------
# 7. PERFORMANCE METRICS
# --------------------------------------------------
total_delay = 0
vehicle_set = set()

# --------------------------------------------------
# 8. Simulation Loop
# --------------------------------------------------
while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()

    # --- Delay Calculation (CORRECT METHOD) ---
    # Each simulation step = 1 second
    # If vehicle speed < 0.1 → vehicle is waiting
    for veh_id in traci.vehicle.getIDList():
        vehicle_set.add(veh_id)
        if traci.vehicle.getSpeed(veh_id) < 0.1:
            total_delay += 1

    # --- Adaptive Control ---
    if MODE == "adaptive":

        current_time = int(traci.simulation.getTime())

        if current_time % 20 == 0:
            for controller in controllers:
                density = controller.get_vehicle_density()
                controller.optimize_signal(density)

# --------------------------------------------------
# 9. Final Summary
# --------------------------------------------------
num_vehicles = len(vehicle_set)
avg_delay = total_delay / num_vehicles if num_vehicles > 0 else 0

print("\n===== PERFORMANCE SUMMARY =====")
print("Mode:", MODE)
print("Total Vehicles:", num_vehicles)
print("Total System Delay:", total_delay)
print("Average Delay per Vehicle:", round(avg_delay, 2))

traci.close()
print("✅ Simulation Ended Cleanly")