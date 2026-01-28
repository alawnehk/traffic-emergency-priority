"""
Emergency Priority System - GPS API Mode

Uses real GPS data from API server instead of SUMO or static files.
Perfect for integration with real emergency services GPS tracking.

Features:
- Connects to GPS API server for real-time vehicle data
- Supports dynamic lookahead distance based on speed
- Multi-ambulance simultaneous tracking
- Real-time traffic light control simulation
"""

import time
import math
from datetime import datetime
from gps_source import APIGPSSource, VehiclePosition

# =============================
# Configuration
# =============================

API_SERVER = "http://localhost:5000"  # GPS API server URL
UPDATE_INTERVAL = 0.5  # seconds between priority checks

# Dynamic Lookahead Distance Configuration
BASE_LOOKAHEAD = 100.0      # Base lookahead distance (meters)
SPEED_MULTIPLIER = 3.0      # Speed multiplier: distance = BASE + (speed * MULTIPLIER)
MIN_LOOKAHEAD = 50.0        # Minimum lookahead distance
MAX_LOOKAHEAD = 200.0       # Maximum lookahead distance

def calculate_lookahead_distance(speed):
    """Calculate lookahead distance based on speed"""
    lookahead = BASE_LOOKAHEAD + (speed * SPEED_MULTIPLIER)
    return max(MIN_LOOKAHEAD, min(lookahead, MAX_LOOKAHEAD))

# =============================
# Intersection GPS Definitions
# =============================

INTERSECTIONS = {
    "B1": {
        "name": "Stephansplatz",
        "center_gps": {"lat": 48.2081, "lon": 16.3738},
        "controlled_distance": 150.0,  # meters from center to detect ambulances
        "traffic_light_control": True,
        "normal_phase": 2
    },
    "B2": {
        "name": "Graben",
        "center_gps": {"lat": 48.2085, "lon": 16.3745},
        "controlled_distance": 150.0,
        "traffic_light_control": True,
        "normal_phase": 1
    }
}

# Track active emergencies at each intersection
ACTIVE_EMERGENCIES = {
    intersection_id: {
        "ambulances": [],  # List of closest ambulances
        "priority_active": False,
        "activated_time": None
    }
    for intersection_id in INTERSECTIONS.keys()
}

# =============================
# GPS Utility Functions
# =============================

def gps_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate distance in meters between two GPS points using Haversine formula
    """
    R = 6371000  # Earth radius in meters
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

# =============================
# Main Priority System
# =============================

def run_priority_system(gps_source=None):
    """
    Run the emergency priority system with GPS API data
    
    Args:
        gps_source: GPSDataSource instance (default: APIGPSSource)
    """
    
    if gps_source is None:
        gps_source = APIGPSSource(API_SERVER)
    
    print("=" * 70)
    print("EMERGENCY PRIORITY SYSTEM - GPS API MODE")
    print("=" * 70)
    print(f"GPS Source: {type(gps_source).__name__}")
    print(f"API Server: {API_SERVER}")
    print(f"Intersections: {len(INTERSECTIONS)}")
    print()
    
    # Check if source is connected
    if not gps_source.is_connected():
        print("ERROR: Cannot connect to GPS data source!")
        print(f"Make sure API server is running: python gps_api_server.py")
        return
    
    print("[OK] Connected to GPS source")
    print("[INFO] Waiting for vehicle data...")
    print()
    
    iteration = 0
    last_stats_time = time.time()
    
    try:
        while True:
            iteration += 1
            
            # Get current vehicle positions
            vehicles = gps_source.get_vehicles()
            
            if not vehicles:
                time.sleep(UPDATE_INTERVAL)
                continue
            
            # Process each intersection
            for intersection_id, intersection_config in INTERSECTIONS.items():
                center_gps = intersection_config["center_gps"]
                controlled_distance = intersection_config["controlled_distance"]
                
                # Find ambulances near this intersection
                nearby_ambulances = []
                
                for vehicle_id, vehicle_pos in vehicles.items():
                    # Only consider ambulances
                    if vehicle_pos.vehicle_type != "ambulance":
                        continue
                    
                    # Calculate distance to intersection center
                    distance = gps_distance(
                        vehicle_pos.latitude,
                        vehicle_pos.longitude,
                        center_gps["lat"],
                        center_gps["lon"]
                    )
                    
                    # Check if within controlled area
                    lookahead_dist = calculate_lookahead_distance(vehicle_pos.speed)
                    total_detection_range = controlled_distance + lookahead_dist
                    
                    if distance <= total_detection_range:
                        nearby_ambulances.append({
                            "id": vehicle_id,
                            "distance": distance,
                            "speed": vehicle_pos.speed,
                            "status": "near" if distance <= controlled_distance else "approaching"
                        })
                
                # Update intersection state
                old_state = ACTIVE_EMERGENCIES[intersection_id]["priority_active"]
                
                if nearby_ambulances:
                    # Sort by distance (closest first)
                    nearby_ambulances.sort(key=lambda x: x["distance"])
                    closest = nearby_ambulances[0]
                    
                    ACTIVE_EMERGENCIES[intersection_id]["ambulances"] = nearby_ambulances
                    
                    # Activate priority
                    if not old_state:
                        ACTIVE_EMERGENCIES[intersection_id]["priority_active"] = True
                        ACTIVE_EMERGENCIES[intersection_id]["activated_time"] = datetime.now()
                        
                        if closest["status"] == "near":
                            print(f"[{iteration:05d}] 🚑 PRIORITY NEAR: {intersection_id} - {closest['id']} "
                                  f"({closest['distance']:.1f}m away, speed: {closest['speed']:.1f} m/s)")
                        else:
                            lookahead = calculate_lookahead_distance(closest['speed'])
                            print(f"[{iteration:05d}] ⏱️  LOOKAHEAD: {intersection_id} - {closest['id']} "
                                  f"approaching ({closest['distance']:.1f}m, lookahead: {lookahead:.1f}m)")
                    else:
                        # Update closest ambulance
                        old_closest = ACTIVE_EMERGENCIES[intersection_id].get("closest_id")
                        if closest["id"] != old_closest:
                            print(f"[{iteration:05d}] 🔄 PRIORITY SWITCH: {intersection_id} "
                                  f"{old_closest or 'none'} → {closest['id']}")
                    
                    ACTIVE_EMERGENCIES[intersection_id]["closest_id"] = closest["id"]
                    
                else:
                    # No ambulances nearby
                    if old_state:
                        # Reset to normal
                        activated_time = ACTIVE_EMERGENCIES[intersection_id]["activated_time"]
                        duration = (datetime.now() - activated_time).total_seconds() if activated_time else 0
                        
                        print(f"[{iteration:05d}] 🚦 RESET: {intersection_id} to normal "
                              f"(priority was active for {duration:.1f}s)")
                        
                        ACTIVE_EMERGENCIES[intersection_id]["priority_active"] = False
                        ACTIVE_EMERGENCIES[intersection_id]["ambulances"] = []
                        ACTIVE_EMERGENCIES[intersection_id]["closest_id"] = None
            
            # Print statistics every 10 iterations
            if time.time() - last_stats_time >= 10:
                total_vehicles = len(vehicles)
                ambulances = sum(1 for v in vehicles.values() if v.vehicle_type == "ambulance")
                cars = sum(1 for v in vehicles.values() if v.vehicle_type == "car")
                active_priorities = sum(1 for v in ACTIVE_EMERGENCIES.values() if v["priority_active"])
                
                print(f"\n[STATS] Vehicles: {total_vehicles} (Ambulances: {ambulances}, Cars: {cars}) | "
                      f"Active Priorities: {active_priorities}\n")
                
                last_stats_time = time.time()
            
            time.sleep(UPDATE_INTERVAL)
    
    except KeyboardInterrupt:
        print("\n\n[SHUTDOWN] Stopping priority system...")
        
        # Print final summary
        print("\nFinal Status:")
        for intersection_id, state in ACTIVE_EMERGENCIES.items():
            if state["priority_active"]:
                print(f"  {intersection_id}: Priority active")
            else:
                print(f"  {intersection_id}: Normal")
    
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_priority_system()
