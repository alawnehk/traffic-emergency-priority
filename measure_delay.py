import traci
import time

USE_PRIORITY = True   # False = without priority | True = with priority

traci.start([
    "sumo",
    "-n", "intersection.net.xml",
    "-r", "routes.xml"
])

TLS_ID = "B1"
EMERGENCY_PHASE = 0
NORMAL_PHASE = 2
AMBULANCE_LANE = "top1B1_0"

stopped_time = 0.0
last_time = None
priority_active = False
measuring = False

# 🔴 Force traffic light to start red for ambulance lane
traci.trafficlight.setPhase(TLS_ID, NORMAL_PHASE)

while True:
    traci.simulationStep()
    sim_time = traci.simulation.getTime()

    if last_time is None:
        last_time = sim_time

    dt = sim_time - last_time
    last_time = sim_time

    vehicle_ids = traci.vehicle.getIDList()
    ambulances = [
        v for v in vehicle_ids
        if traci.vehicle.getTypeID(v) == "ambulance"
    ]

    if ambulances:
        amb = ambulances[0]
        lane = traci.vehicle.getLaneID(amb)
        speed = traci.vehicle.getSpeed(amb)

        # Start measurement when ambulance reaches approach lane
        if lane == AMBULANCE_LANE:
            measuring = True

            # Apply priority if enabled
            if USE_PRIORITY and not priority_active:
                traci.trafficlight.setPhase(TLS_ID, EMERGENCY_PHASE)
                priority_active = True

            # If speed near zero → actual stop
            if speed < 0.1:
                stopped_time += dt

        # Left approach lane → measurement complete
        elif measuring:
            break

    time.sleep(0.05)

traci.close()

mode = "WITH priority" if USE_PRIORITY else "WITHOUT priority"

print("\n========== RESULT ==========")
print(f"Mode: {mode}")
print(f"Ambulance STOPPED time: {stopped_time:.2f} seconds")
print("============================")
