"""
Hybrid SUMO-GPS Emergency Priority System

This system bridges SUMO simulation with real GPS logic:
- Reads vehicle positions from SUMO TraCI
- Converts SUMO coordinates to realistic GPS coordinates
- Uses GPS-based emergency priority detection
- Controls traffic lights based on GPS proximity calculations

This allows testing of GPS algorithms within SUMO's traffic simulation.
"""

import traci
import time
import math
from dataclasses import dataclass
from typing import Dict, List, Optional

# =============================
# Configuration
# =============================

# SUMO to GPS Coordinate Conversion
# Map SUMO network coordinates to real-world GPS center point
SUMO_TO_GPS_CONFIG = {
    "center_lat": 48.2081,           # Vienna Stephansplatz latitude
    "center_lon": 16.3738,           # Vienna Stephansplatz longitude
    "meters_per_degree_lat": 111000, # Meters per degree latitude (constant)
    "meters_per_degree_lon": 73500   # Meters per degree longitude at Vienna latitude
}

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
# GPS Conversion Utilities
# =============================

@dataclass
class GPSCoordinate:
    """GPS coordinate representation"""
    latitude: float
    longitude: float
    
    def distance_to(self, other: 'GPSCoordinate') -> float:
        """Calculate distance in meters using Haversine formula"""
        lat1, lon1 = self.latitude, self.longitude
        lat2, lon2 = other.latitude, other.longitude
        
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        # Haversine formula
        a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        R = 6371000  # Earth radius in meters
        
        return R * c

class SUMOToGPSConverter:
    """Converts SUMO coordinates to GPS coordinates"""
    
    def __init__(self, config: Dict):
        self.center_lat = config["center_lat"]
        self.center_lon = config["center_lon"]
        self.meters_per_deg_lat = config["meters_per_degree_lat"]
        self.meters_per_deg_lon = config["meters_per_degree_lon"]
    
    def sumo_to_gps(self, x: float, y: float) -> GPSCoordinate:
        """Convert SUMO (x, y) to GPS (lat, lon)"""
        # SUMO origin (0,0) is at the center
        delta_lat = y / self.meters_per_deg_lat
        delta_lon = x / self.meters_per_deg_lon
        
        lat = self.center_lat + delta_lat
        lon = self.center_lon + delta_lon
        
        return GPSCoordinate(lat, lon)
    
    def gps_to_sumo(self, lat: float, lon: float) -> tuple:
        """Convert GPS (lat, lon) to SUMO (x, y)"""
        delta_lat = lat - self.center_lat
        delta_lon = lon - self.center_lon
        
        x = delta_lon * self.meters_per_deg_lon
        y = delta_lat * self.meters_per_deg_lat
        
        return (x, y)

# Initialize converter
converter = SUMOToGPSConverter(SUMO_TO_GPS_CONFIG)

# =============================
# Lane GPS Definitions
# Map SUMO lanes to their GPS coordinates and lengths
# =============================

LANES_GPS = {
    "top1B1_0": {
        "start_gps": GPSCoordinate(48.2100, 16.3738),  # North approach
        "end_gps": GPSCoordinate(48.2081, 16.3738),    # Intersection center
        "length": 200.0
    },
    "A1B1_0": {
        "start_gps": GPSCoordinate(48.2081, 16.3700),  # East approach
        "end_gps": GPSCoordinate(48.2081, 16.3738),    # Intersection center
        "length": 150.0
    },
    # Add more lanes as needed
}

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
        "lookahead_lanes": {
            "top1B1_0": ["top1B1"],
            "A1B1_0": ["A1B1"]
        },
        "active_emergencies": {},         # {lane: [ambulance_ids]}
        "pending_emergencies": {},        # {lane: [approaching ambulances]}
        "priority_active": False,
        "priority_activated_time": None
    }
}

# =============================
# Start SUMO Simulation
# =============================

print("Starting SUMO simulation with hybrid GPS system...")
traci.start([
    "sumo-gui",
    "-n", "intersection.net.xml",
    "-r", "routes.xml"
])

# Set all traffic lights to normal phase
for tls_id, cfg in JUNCTIONS.items():
    traci.trafficlight.setPhase(tls_id, cfg["normal_phase"])

print("Hybrid SUMO-GPS system initialized")
print(f"Center GPS: {SUMO_TO_GPS_CONFIG['center_lat']}, {SUMO_TO_GPS_CONFIG['center_lon']}")

# =============================
# Main Loop
# =============================

simulation_step = 0

try:
    while True:
        traci.simulationStep()
        simulation_step += 1
        
        vehicle_ids = traci.vehicle.getIDList()
        
        for tls_id, cfg in JUNCTIONS.items():
            
            # ===== Update Current Ambulances =====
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
            
            # ===== Lookahead Detection (GPS-based) =====
            # Find ambulances on predecessor lanes approaching the intersection
            for vid in vehicle_ids:
                vehicle_type = traci.vehicle.getTypeID(vid)
                if vehicle_type != "ambulance":
                    continue
                
                # Get SUMO position
                lane = traci.vehicle.getLaneID(vid)
                if lane not in cfg["lookahead_lanes"]:
                    continue
                
                speed = traci.vehicle.getSpeed(vid)
                lookahead_dist = calculate_lookahead_distance(speed)
                
                # Get position within lane
                pos_in_lane = traci.vehicle.getLanePosition(vid)
                lane_length = traci.lane.getLength(lane)
                
                # Find all lookahead lane targets for this controlled lane
                for target_lane, lookahead_lanes in cfg["lookahead_lanes"].items():
                    if lane not in lookahead_lanes:
                        continue
                    
                    # Vehicle approaching if close enough to lane end
                    distance_to_end = lane_length - pos_in_lane
                    if distance_to_end >= (lane_length - lookahead_dist):
                        if target_lane not in cfg["pending_emergencies"]:
                            cfg["pending_emergencies"][target_lane] = []
                        if vid not in cfg["pending_emergencies"][target_lane]:
                            print(f"⏱️  LOOKAHEAD: Ambulance {vid} detected approaching {target_lane} "
                                  f"(distance: {distance_to_end:.1f}m, lookahead: {lookahead_dist:.1f}m)")
                            cfg["pending_emergencies"][target_lane].append(vid)
            
            # ===== Direct Detection (on controlled lanes) =====
            for vid in vehicle_ids:
                vehicle_type = traci.vehicle.getTypeID(vid)
                if vehicle_type != "ambulance":
                    continue
                
                lane = traci.vehicle.getLaneID(vid)
                
                # Check if this lane is controlled
                if lane not in cfg["rules"]:
                    continue
                
                # Add to active emergencies if not already there
                if lane not in cfg["active_emergencies"]:
                    cfg["active_emergencies"][lane] = []
                
                if vid not in cfg["active_emergencies"][lane]:
                    print(f"🚑 LOCK: Ambulance {vid} on controlled lane {lane}")
                    cfg["active_emergencies"][lane].append(vid)
                    
                    # Remove from pending
                    if lane in cfg["pending_emergencies"]:
                        cfg["pending_emergencies"][lane] = [
                            v for v in cfg["pending_emergencies"][lane] if v != vid
                        ]
            
            # ===== Priority Selection (Closest Ambulance) =====
            all_emergencies = {**cfg["active_emergencies"], **cfg["pending_emergencies"]}
            
            if all_emergencies:
                # Find closest ambulance across all lanes
                closest_ambulance = None
                closest_lane = None
                min_distance = float('inf')
                
                for lane, ambulances in all_emergencies.items():
                    for vid in ambulances:
                        # Get GPS position
                        try:
                            sumo_x, sumo_y = traci.vehicle.getPosition(vid)
                            gps_coord = converter.sumo_to_gps(sumo_x, sumo_y)
                            
                            # Get lane center GPS
                            if lane in LANES_GPS:
                                lane_gps = LANES_GPS[lane]["end_gps"]
                                distance = gps_coord.distance_to(lane_gps)
                                
                                if distance < min_distance:
                                    min_distance = distance
                                    closest_ambulance = vid
                                    closest_lane = lane
                        except:
                            pass
                
                # Set green phase for closest ambulance's lane
                if closest_ambulance and closest_lane:
                    phase = cfg["rules"][closest_lane]["phase"]
                    current_phase = traci.trafficlight.getPhase(tls_id)
                    
                    if current_phase != phase:
                        traci.trafficlight.setPhase(tls_id, phase)
                        print(f"🚅 Priority direct: {closest_ambulance} on {closest_lane} "
                              f"(distance: {min_distance:.1f}m) → phase {phase}")
            else:
                # Reset to normal phase
                current_phase = traci.trafficlight.getPhase(tls_id)
                if current_phase != cfg["normal_phase"]:
                    traci.trafficlight.setPhase(tls_id, cfg["normal_phase"])
                    cfg["priority_active"] = False
                    print(f"🚦 Resetting {tls_id} to normal phase {cfg['normal_phase']}")
        
        time.sleep(0.05)
        
except KeyboardInterrupt:
    print("\nShutting down SUMO simulation...")
finally:
    traci.close()
