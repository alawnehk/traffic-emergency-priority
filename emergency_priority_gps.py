#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Emergency Priority System with GPS Data Integration
Supports both real GPS data and SUMO simulation
"""

import json
import time
from gps_source import (
    GPSDataSource, JSONFileGPSSource, CSVGPSSource, 
    MockGPSSource, GPSToLaneMapper
)

# =============================
# Configuration
# =============================
USE_GPS = True  # Set to True for GPS, False for SUMO

GPS_SOURCE_TYPE = "mock"  # Options: "mock", "json", "csv"
GPS_JSON_FILE = "gps_data.json"
GPS_CSV_FILE = "gps_data.csv"
NETWORK_CONFIG_FILE = "network_config.json"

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
# Initialize GPS Data Source
# =============================
def initialize_gps_source(source_type: str) -> GPSDataSource:
    """Initialize the appropriate GPS data source"""
    if source_type == "json":
        return JSONFileGPSSource(GPS_JSON_FILE)
    elif source_type == "csv":
        return CSVGPSSource(GPS_CSV_FILE)
    else:  # mock
        return MockGPSSource()


# =============================
# Load Network Configuration
# =============================
def load_network_config(filepath: str) -> dict:
    """Load network configuration from JSON file"""
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
        print(f"✅ Network configuration loaded: {config['network_name']}")
        return config
    except Exception as e:
        print(f"❌ Error loading network config: {e}")
        return {}


# =============================
# Junction State Management
# =============================
JUNCTIONS = {
    "B1": {
        "name": "Stephansplatz",
        "normal_phase": 2,
        "emergency_phase": 0,
        "active_emergencies": {},      # {lane: [ambulance_id_1, ambulance_id_2, ...]}
        "pending_emergencies": {},     # {lane: [ambulances_approaching]}
        "priority_active": False,
        "current_priority_lane": None,
        "last_priority_update": None
    },
    "B2": {
        "name": "Graben",
        "normal_phase": 1,
        "emergency_phase": 0,
        "active_emergencies": {},
        "pending_emergencies": {},
        "priority_active": False,
        "current_priority_lane": None,
        "last_priority_update": None
    }
}

# Initialize GPS and network resources
print("=" * 60)
print("Emergency Priority System - GPS Integration Mode")
print("=" * 60)

if USE_GPS:
    gps_source = initialize_gps_source(GPS_SOURCE_TYPE)
    network_config = load_network_config(NETWORK_CONFIG_FILE)
    lane_mapper = GPSToLaneMapper(network_config)
    
    if not gps_source.is_connected():
        print(f"⚠️  Warning: GPS source '{GPS_SOURCE_TYPE}' not connected")
        print("   Falling back to mock GPS data")
        gps_source = MockGPSSource()
    else:
        print(f"✅ GPS source connected: {GPS_SOURCE_TYPE}")
else:
    print("⚠️  SUMO simulation mode (GPS disabled)")

print("=" * 60)


# =============================
# Main Loop (GPS Mode)
# =============================
def run_gps_mode():
    """Run emergency priority system using real GPS data"""
    print("\n🚑 Starting GPS-based emergency priority system...")
    print("Press Ctrl+C to stop\n")
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            current_time = time.time()
            
            # Get vehicle positions from GPS source
            vehicles = gps_source.get_vehicles()
            
            if not vehicles:
                print(f"⏳ [{iteration}] No vehicles detected")
                time.sleep(1)
                continue
            
            # Extract ambulances from vehicles
            ambulances = {
                vid: pos for vid, pos in vehicles.items()
                if pos.vehicle_type == "ambulance"
            }
            
            if ambulances:
                print(f"\n[{iteration}] GPS Update - {len(ambulances)} ambulance(s) detected")
            
            # Process each junction
            for junction_id, junction_cfg in JUNCTIONS.items():
                # ========= Clean up expired ambulances ==========
                for lane in list(junction_cfg["active_emergencies"].keys()):
                    remaining = [
                        vid for vid in junction_cfg["active_emergencies"][lane]
                        if vid in ambulances
                    ]
                    if remaining:
                        junction_cfg["active_emergencies"][lane] = remaining
                    else:
                        del junction_cfg["active_emergencies"][lane]
                        print(f"🚑 [{junction_id}] RELEASE → All ambulances left {lane}")
                
                # ========= Detect ambulances near junction ==========
                for amb_id, amb_pos in ambulances.items():
                    nearest_junction, nearest_lane, distance = lane_mapper.get_nearest_lane(amb_pos)
                    
                    if nearest_junction == junction_id and nearest_lane:
                        lookahead = calculate_lookahead_distance(amb_pos.speed)
                        
                        # Check if ambulance is within lookahead distance
                        if distance <= lookahead:
                            # Add to pending or active emergencies
                            if distance <= 50:  # Close to intersection
                                if nearest_lane not in junction_cfg["active_emergencies"]:
                                    junction_cfg["active_emergencies"][nearest_lane] = []
                                
                                if amb_id not in junction_cfg["active_emergencies"][nearest_lane]:
                                    junction_cfg["active_emergencies"][nearest_lane].append(amb_id)
                                    print(f"🚑 [{junction_id}] LOCK → {amb_id} on {nearest_lane}")
                            else:
                                # Still approaching
                                if nearest_lane not in junction_cfg["pending_emergencies"]:
                                    junction_cfg["pending_emergencies"][nearest_lane] = []
                                
                                if amb_id not in junction_cfg["pending_emergencies"][nearest_lane]:
                                    junction_cfg["pending_emergencies"][nearest_lane].append(amb_id)
                                    print(f"⏱️  [{junction_id}] LOOKAHEAD → {amb_id} at {distance:.0f}m away (Speed: {amb_pos.speed:.1f} m/s)")
                
                # ========= Execute priority for closest ambulance ==========
                all_emergencies = {}
                all_emergencies.update(junction_cfg["active_emergencies"])
                for lane, ambulances_list in junction_cfg["pending_emergencies"].items():
                    if lane not in all_emergencies:
                        all_emergencies[lane] = []
                    all_emergencies[lane].extend(ambulances_list)
                
                if all_emergencies:
                    # Find closest ambulance
                    closest_ambulance = None
                    closest_lane = None
                    closest_distance = float('inf')
                    is_pending = False
                    
                    for lane, amb_list in all_emergencies.items():
                        for amb_id in amb_list:
                            if amb_id in ambulances:
                                amb_pos = ambulances[amb_id]
                                _, _, distance = lane_mapper.get_nearest_lane(amb_pos)
                                
                                if distance < closest_distance:
                                    closest_distance = distance
                                    closest_ambulance = amb_id
                                    closest_lane = lane
                                    is_pending = amb_id in junction_cfg["pending_emergencies"].get(lane, [])
                    
                    # Set traffic light priority
                    if closest_ambulance and closest_lane:
                        if not junction_cfg["priority_active"] or \
                           junction_cfg["current_priority_lane"] != closest_lane:
                            
                            priority_type = "early" if is_pending else "direct"
                            speed = ambulances[closest_ambulance].speed
                            
                            junction_cfg["priority_active"] = True
                            junction_cfg["current_priority_lane"] = closest_lane
                            junction_cfg["last_priority_update"] = current_time
                            
                            print(f"🚅 [{junction_id}] Priority {priority_type} → {closest_ambulance} " +
                                  f"(Distance: {closest_distance:.1f}m, Speed: {speed:.1f} m/s)")
                            print(f"    Setting phase to {junction_cfg['emergency_phase']} " +
                                  f"(Lane: {closest_lane})")
                else:
                    # No ambulances → reset to normal
                    if junction_cfg["priority_active"]:
                        junction_cfg["priority_active"] = False
                        junction_cfg["current_priority_lane"] = None
                        print(f"🚦 [{junction_id}] Resetting to normal phase {junction_cfg['normal_phase']}")
            
            time.sleep(1)  # Update every 1 second
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Shutting down system...")
        print("=" * 60)


# =============================
# Test GPS Integration
# =============================
if __name__ == "__main__":
    if USE_GPS:
        run_gps_mode()
    else:
        print("ℹ️  GPS mode disabled. Set USE_GPS=True to enable")
        print("   Or use 'emergency_priority.py' for SUMO simulation")
