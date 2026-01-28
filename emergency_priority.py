import traci
import time

traci.start([
    "sumo-gui",
    "-n", "intersection.net.xml",
    "-r", "routes.xml"
])

# =============================
# Dynamic Lookahead Distance Configuration
# =============================
BASE_LOOKAHEAD = 100.0      # Base lookahead distance (meters)
SPEED_MULTIPLIER = 3.0      # Speed multiplier: distance = BASE + (speed * MULTIPLIER)
MIN_LOOKAHEAD = 50.0        # Minimum lookahead distance
MAX_LOOKAHEAD = 200.0       # Maximum lookahead distance

def calculate_lookahead_distance(speed):
    """Calculate lookahead distance based on speed"""
    lookahead = BASE_LOOKAHEAD + (speed * SPEED_MULTIPLIER)
    return max(MIN_LOOKAHEAD, min(lookahead, MAX_LOOKAHEAD))

# =============================
# Define Junctions and Their Rules
# =============================
JUNCTIONS = {
    "B1": {
        "normal_phase": 2,
        "rules": {
            "top1B1_0": { "phase": 0, "name": "NORTH" },
            "A1B1_0":   { "phase": 2, "name": "EAST"  }
        },
        "lookahead_lanes": {              # Adjacent lanes (before intersection)
            "top1B1_0": ["top1B1"],       # lane_id: [predecessor_lanes]
            "A1B1_0": ["A1B1"]
        },
        "active_emergencies": {},         # {lane: [ambulance_id_1, ambulance_id_2, ...]}
        "pending_emergencies": {},        # {lane: [approaching ambulances before reaching lane]}
        "priority_active": False,         # Is green currently set for any ambulance?
        "priority_activated_time": None   # Time when early priority was activated
    },

    # Example second junction (edit values later)
    # "B2": {
    #     "normal_phase": 1,
    #     "rules": {
    #         "laneX_0": { "phase": 0, "name": "NORTH" },
    #         "laneY_0": { "phase": 2, "name": "WEST"  }
    #     },
    #     "lookahead_lanes": {
    #         "laneX_0": ["laneX"],
    #         "laneY_0": ["laneY"]
    #     },
    #     "active_emergencies": {},
    #     "pending_emergencies": {},
    #     "priority_active": False,
    #     "priority_activated_time": None
    # }
}

# Set all traffic lights to normal phase
for tls_id, cfg in JUNCTIONS.items():
    traci.trafficlight.setPhase(tls_id, cfg["normal_phase"])

# =============================
# Main Loop
# =============================
while True:
    traci.simulationStep()

    vehicle_ids = traci.vehicle.getIDList()

    for tls_id, cfg in JUNCTIONS.items():

        # ========= Update Current Ambulances ==========
        # Remove ambulances that left the intersection
        lanes_to_remove = []
        for lane, ambulances in cfg["active_emergencies"].items():
            still_present = [v for v in ambulances if v in vehicle_ids]
            if still_present:
                cfg["active_emergencies"][lane] = still_present
            else:
                lanes_to_remove.append(lane)

        for lane in lanes_to_remove:
            del cfg["active_emergencies"][lane]
            print(f"🚑 [{tls_id}] RELEASE → All ambulances left {lane}")

        # ========= Search for Adjacent Ambulances (Lookahead) ==========
        # Update pending ambulances (approaching)
        for lane_id in cfg.get("pending_emergencies", {}):
            if lane_id not in cfg.get("pending_emergencies", {}):
                cfg["pending_emergencies"][lane_id] = []

        pending_to_remove = []
        for lane_id, ambulances in cfg.get("pending_emergencies", {}).items():
            still_approaching = []
            for vid in ambulances:
                if vid in vehicle_ids:
                    current_lane = traci.vehicle.getLaneID(vid)
                    # Check if ambulance moved to intersection lane
                    if current_lane in cfg["rules"]:
                        # Moved from pending to active
                        if lane_id not in cfg["active_emergencies"]:
                            cfg["active_emergencies"][lane_id] = []
                        cfg["active_emergencies"][lane_id].append(vid)
                    else:
                        still_approaching.append(vid)
                
            if still_approaching:
                cfg["pending_emergencies"][lane_id] = still_approaching
            else:
                pending_to_remove.append(lane_id)

        for lane_id in pending_to_remove:
            del cfg["pending_emergencies"][lane_id]

        # ========= Detect New Ambulances on Adjacent Lanes ==========
        for target_lane, lookahead_lane_list in cfg.get("lookahead_lanes", {}).items():
            for lookahead_lane in lookahead_lane_list:
                for vid in vehicle_ids:
                    if traci.vehicle.getTypeID(vid) == "ambulance":
                        lane = traci.vehicle.getLaneID(vid)
                        
                        if lane == lookahead_lane:
                            speed = traci.vehicle.getSpeed(vid)
                            distance = traci.vehicle.getLanePosition(vid)
                            lookahead_dist = calculate_lookahead_distance(speed)
                            
                            # Check if ambulance is within lookahead distance
                            if distance >= (traci.lane.getLength(lane) - lookahead_dist):
                                # Approaching the intersection
                                if target_lane not in cfg["pending_emergencies"]:
                                    cfg["pending_emergencies"][target_lane] = []
                                
                                if vid not in cfg["pending_emergencies"][target_lane]:
                                    cfg["pending_emergencies"][target_lane].append(vid)
                                    print(f"⏱️  [{tls_id}] LOOKAHEAD → {vid} at {lookahead_dist:.0f}m away (Speed: {speed:.1f} m/s)")

        # ========= Detect Ambulances on Intersection Lanes ==========
        for vid in vehicle_ids:
            if traci.vehicle.getTypeID(vid) == "ambulance":
                lane = traci.vehicle.getLaneID(vid)
                if lane in cfg["rules"]:
                    # Add ambulance to list if not already present
                    if lane not in cfg["active_emergencies"]:
                        cfg["active_emergencies"][lane] = []
                    
                    if vid not in cfg["active_emergencies"][lane]:
                        cfg["active_emergencies"][lane].append(vid)
                        print(f"🚑 [{tls_id}] LOCK → {vid} on {lane}")

        # ========= Execute Priority for Closest Ambulance ==========
        # Combine active and pending ambulances
        all_emergencies = {}
        for lane, ambulances in cfg["active_emergencies"].items():
            all_emergencies[lane] = ambulances.copy()
        
        for lane, ambulances in cfg.get("pending_emergencies", {}).items():
            if lane not in all_emergencies:
                all_emergencies[lane] = []
            all_emergencies[lane].extend(ambulances)

        if all_emergencies:
            # Search for closest ambulance on any lane (active or pending)
            closest_ambulance = None
            closest_lane = None
            closest_dist = -1
            is_pending = False

            for lane, ambulances in all_emergencies.items():
                for vid in ambulances:
                    if vid in vehicle_ids:
                        dist = traci.vehicle.getLanePosition(vid)
                        if dist > closest_dist:
                            closest_dist = dist
                            closest_ambulance = vid
                            closest_lane = lane
                            is_pending = lane in cfg.get("pending_emergencies", {}) and vid in cfg["pending_emergencies"].get(lane, [])

            # Set light for lane with closest ambulance
            if closest_ambulance and closest_lane:
                phase = cfg["rules"][closest_lane]["phase"]
                if not cfg["priority_active"] or cfg.get("current_priority_lane") != closest_lane:
                    traci.trafficlight.setPhase(tls_id, phase)
                    cfg["priority_active"] = True
                    cfg["current_priority_lane"] = closest_lane
                    priority_type = "early" if is_pending else "direct"
                    speed = traci.vehicle.getSpeed(closest_ambulance)
                    print(f"🚅 [{tls_id}] Priority {priority_type} → {closest_ambulance} (Distance: {closest_dist:.1f}m, Speed: {speed:.1f} m/s)")
        else:
            # No ambulances → return to normal phase
            if cfg["priority_active"]:
                traci.trafficlight.setPhase(tls_id, cfg["normal_phase"])
                cfg["priority_active"] = False
                cfg["current_priority_lane"] = None

    time.sleep(0.1)

traci.close()
