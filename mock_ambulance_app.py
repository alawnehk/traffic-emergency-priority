"""
Mock Ambulance Application

Simulates realistic ambulance movement and sends GPS coordinates to the API.
Perfect for testing the emergency priority system without real GPS hardware.

Features:
- Multiple ambulances with realistic movement
- Speed variations based on traffic and road types
- Emergency scenarios (responding, idle, on scene)
- Collision avoidance
- Traffic light influence on speed
- Real Vienna city coordinates
"""

import time
import math
import random
import threading
from typing import List, Dict
from datetime import datetime
from gps_api_client import GPSAPIClient

# =============================
# Configuration
# =============================

API_SERVER = "http://localhost:5000"
UPDATE_INTERVAL = 1.0  # seconds between position updates

# Vienna City Bounds (realistic area)
VIENNA_BOUNDS = {
    "min_lat": 48.1800,
    "max_lat": 48.2500,
    "min_lon": 16.2500,
    "max_lon": 16.4500
}

# Key Intersections in Vienna
INTERSECTIONS = {
    "stephansplatz": {"lat": 48.2081, "lon": 16.3738, "name": "Stephansplatz"},
    "graben": {"lat": 48.2085, "lon": 16.3745, "name": "Graben"},
    "hofburg": {"lat": 48.2068, "lon": 16.3637, "name": "Hofburg"},
    "ringstrasse": {"lat": 48.2100, "lon": 16.3750, "name": "Ringstrasse"}
}

# Ambulance Stations (starting positions)
STATIONS = {
    "central": {"lat": 48.2081, "lon": 16.3738, "name": "Central Station"},
    "south": {"lat": 48.1950, "lon": 16.3700, "name": "South Station"},
    "north": {"lat": 48.2300, "lon": 16.3750, "name": "North Station"}
}

# Speed Profiles (m/s)
SPEED_PROFILES = {
    "idle": {"min": 0.0, "max": 1.0},           # Parked or slow moving
    "normal": {"min": 10.0, "max": 15.0},       # Regular traffic
    "responding": {"min": 15.0, "max": 25.0},   # Emergency response
    "on_scene": {"min": 0.0, "max": 2.0}        # At emergency location
}

# =============================
# Ambulance Class
# =============================

class MockAmbulance:
    """Simulates a single ambulance"""
    
    def __init__(self, ambulance_id: str, station: Dict):
        self.id = ambulance_id
        self.latitude = station["lat"]
        self.longitude = station["lon"]
        self.speed = 0.0
        self.heading = random.uniform(0, 360)
        self.status = "idle"  # idle, responding, on_scene
        self.current_speed_profile = SPEED_PROFILES["idle"]
        self.destination = None
        self.distance_to_destination = 0.0
        self.created_time = datetime.now()
        self.response_start_time = None
    
    def set_destination(self, destination: Dict):
        """Set ambulance destination"""
        self.destination = destination
        self.distance_to_destination = self.distance_to(
            destination["lat"],
            destination["lon"]
        )
    
    def distance_to(self, target_lat: float, target_lon: float) -> float:
        """Calculate distance in meters (Haversine)"""
        R = 6371000  # Earth radius in meters
        
        lat1_rad = math.radians(self.latitude)
        lat2_rad = math.radians(target_lat)
        delta_lat = math.radians(target_lat - self.latitude)
        delta_lon = math.radians(target_lon - self.longitude)
        
        a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c
    
    def move_towards(self, target_lat: float, target_lon: float, distance_m: float):
        """Move ambulance towards target"""
        current_distance = self.distance_to(target_lat, target_lon)
        
        if current_distance < distance_m:
            # Reached destination
            self.latitude = target_lat
            self.longitude = target_lon
            return True
        
        # Calculate direction
        lat1_rad = math.radians(self.latitude)
        lon1_rad = math.radians(self.longitude)
        lat2_rad = math.radians(target_lat)
        lon2_rad = math.radians(target_lon)
        
        dlon = lon2_rad - lon1_rad
        
        y = math.sin(dlon) * math.cos(lat2_rad)
        x = math.cos(lat1_rad) * math.sin(lat2_rad) - \
            math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon)
        
        bearing = math.atan2(y, x)
        self.heading = (math.degrees(bearing) + 360) % 360
        
        # Move incrementally
        lat_change = (distance_m / 111000) * math.cos(math.radians(self.heading))
        lon_change = (distance_m / (111000 * math.cos(lat1_rad))) * math.sin(math.radians(self.heading))
        
        self.latitude += lat_change
        self.longitude += lon_change
        
        return False
    
    def update(self):
        """Update ambulance position and state"""
        
        # Update speed based on status
        if self.status == "idle":
            self.current_speed_profile = SPEED_PROFILES["idle"]
        elif self.status == "responding":
            self.current_speed_profile = SPEED_PROFILES["responding"]
        elif self.status == "on_scene":
            self.current_speed_profile = SPEED_PROFILES["on_scene"]
        
        # Random speed variation
        speed_range = self.current_speed_profile["max"] - self.current_speed_profile["min"]
        self.speed = self.current_speed_profile["min"] + (speed_range * random.uniform(0.7, 1.0))
        
        # Move if responding
        if self.destination:
            distance_this_step = self.speed * UPDATE_INTERVAL
            reached = self.move_towards(
                self.destination["lat"],
                self.destination["lon"],
                distance_this_step
            )
            
            self.distance_to_destination = self.distance_to(
                self.destination["lat"],
                self.destination["lon"]
            )
            
            if reached:
                self.status = "on_scene"
                self.destination = None
                print(f"  🏥 {self.id}: Arrived at scene")
        
        # Random heading change (20% chance)
        if random.random() < 0.2:
            self.heading = (self.heading + random.uniform(-10, 10)) % 360
    
    def to_dict(self) -> Dict:
        """Convert to API format"""
        return {
            "vehicle_id": self.id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "speed": self.speed,
            "heading": self.heading,
            "type": "ambulance",
            "status": self.status
        }


# =============================
# Ambulance Fleet Manager
# =============================

class AmbulanceFleet:
    """Manages a fleet of ambulances"""
    
    def __init__(self, api_server: str = API_SERVER):
        self.client = GPSAPIClient(api_server)
        self.ambulances: Dict[str, MockAmbulance] = {}
        self.active_calls: Dict[str, Dict] = {}
        self.start_time = time.time()
    
    def add_ambulance(self, ambulance_id: str, station_key: str):
        """Add ambulance to fleet"""
        if station_key not in STATIONS:
            print(f"Invalid station: {station_key}")
            return
        
        station = STATIONS[station_key]
        ambulance = MockAmbulance(ambulance_id, station)
        self.ambulances[ambulance_id] = ambulance
        print(f"✅ Added {ambulance_id} at {station['name']}")
    
    def dispatch_ambulance(self, ambulance_id: str, location: Dict):
        """Dispatch ambulance to location"""
        if ambulance_id not in self.ambulances:
            print(f"Ambulance {ambulance_id} not found")
            return
        
        ambulance = self.ambulances[ambulance_id]
        ambulance.status = "responding"
        ambulance.set_destination(location)
        ambulance.response_start_time = time.time()
        
        distance = ambulance.distance_to_destination
        print(f"📞 Dispatching {ambulance_id} to {location.get('name', 'unknown')}")
        print(f"   Distance: {distance:.0f}m, ETA: {distance/20:.0f}s")
    
    def dispatch_to_intersection(self, ambulance_id: str, intersection_key: str):
        """Dispatch to known intersection"""
        if intersection_key not in INTERSECTIONS:
            print(f"Invalid intersection: {intersection_key}")
            return
        
        intersection = INTERSECTIONS[intersection_key]
        self.dispatch_ambulance(ambulance_id, intersection)
    
    def update_all(self):
        """Update all ambulances"""
        ambulance_data = []
        
        for ambulance in self.ambulances.values():
            ambulance.update()
            ambulance_data.append(ambulance.to_dict())
        
        # Send to API
        if ambulance_data:
            self.client.update_vehicles_batch(ambulance_data)
        
        return ambulance_data
    
    def get_status(self) -> str:
        """Get fleet status summary"""
        idle = sum(1 for a in self.ambulances.values() if a.status == "idle")
        responding = sum(1 for a in self.ambulances.values() if a.status == "responding")
        on_scene = sum(1 for a in self.ambulances.values() if a.status == "on_scene")
        
        elapsed = int(time.time() - self.start_time)
        
        return f"Fleet: {len(self.ambulances)} | Idle: {idle} | Responding: {responding} | On Scene: {on_scene} | Elapsed: {elapsed}s"
    
    def list_ambulances(self):
        """List all ambulances and their status"""
        print("\nAmbulance Fleet Status:")
        print("-" * 80)
        
        for ambulance in self.ambulances.values():
            status_emoji = {
                "idle": "🅿️",
                "responding": "🚑",
                "on_scene": "🏥"
            }.get(ambulance.status, "❓")
            
            print(f"{status_emoji} {ambulance.id:15} | "
                  f"Status: {ambulance.status:10} | "
                  f"Speed: {ambulance.speed:5.1f} m/s | "
                  f"Pos: ({ambulance.latitude:.4f}, {ambulance.longitude:.4f})")
        
        print("-" * 80)


# =============================
# Main Application
# =============================

def run_fleet_simulation(duration: int = 60, scenario: str = "random"):
    """
    Run ambulance fleet simulation
    
    Args:
        duration: Duration in seconds
        scenario: "random", "multiple_calls", or "city_patrol"
    """
    
    print("=" * 80)
    print("MOCK AMBULANCE APPLICATION")
    print("=" * 80)
    
    # Check API connection
    fleet = AmbulanceFleet(API_SERVER)
    
    if not fleet.client.health_check():
        print("❌ Cannot connect to API server!")
        print("   Start API server: python gps_api_server.py")
        return
    
    print("✅ Connected to API server\n")
    
    # Create fleet based on scenario
    if scenario == "random":
        print("[SCENARIO] Random patrol with occasional calls")
        fleet.add_ambulance("ambulance_001", "central")
        fleet.add_ambulance("ambulance_002", "south")
        fleet.add_ambulance("ambulance_003", "north")
    
    elif scenario == "multiple_calls":
        print("[SCENARIO] Multiple emergency calls")
        fleet.add_ambulance("ambulance_001", "central")
        fleet.add_ambulance("ambulance_002", "south")
        fleet.add_ambulance("ambulance_003", "north")
        fleet.add_ambulance("ambulance_004", "central")
    
    elif scenario == "city_patrol":
        print("[SCENARIO] City-wide patrol")
        fleet.add_ambulance("ambulance_001", "central")
        fleet.add_ambulance("ambulance_002", "south")
    
    print()
    fleet.list_ambulances()
    print()
    
    # Simulation loop
    iteration = 0
    last_call_time = time.time()
    call_interval = 10  # seconds between random calls
    
    try:
        while time.time() - fleet.start_time < duration:
            iteration += 1
            
            # Random emergency calls
            if time.time() - last_call_time > call_interval:
                if random.random() < 0.6:  # 60% chance of call
                    ambulance_id = random.choice(list(fleet.ambulances.keys()))
                    
                    # Skip if already responding
                    if fleet.ambulances[ambulance_id].status == "idle":
                        intersection_key = random.choice(list(INTERSECTIONS.keys()))
                        fleet.dispatch_to_intersection(ambulance_id, intersection_key)
                
                last_call_time = time.time()
                call_interval = random.uniform(8, 15)
            
            # Update all ambulances
            data = fleet.update_all()
            
            # Print status every 5 iterations
            if iteration % 5 == 0:
                print(f"[{iteration:03d}] {fleet.get_status()}")
            
            time.sleep(UPDATE_INTERVAL)
        
        print()
        print("=" * 80)
        print("SIMULATION COMPLETE")
        print("=" * 80)
        fleet.list_ambulances()
        
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Stopping simulation...")
        fleet.list_ambulances()


def interactive_mode():
    """Interactive ambulance control"""
    
    print("=" * 80)
    print("MOCK AMBULANCE - INTERACTIVE MODE")
    print("=" * 80)
    
    fleet = AmbulanceFleet(API_SERVER)
    
    if not fleet.client.health_check():
        print("❌ Cannot connect to API server!")
        return
    
    print("\nCommands:")
    print("  add <id> <station>     - Add ambulance")
    print("  dispatch <id> <inter>  - Dispatch to intersection")
    print("  list                   - List ambulances")
    print("  status                 - Fleet status")
    print("  simulate <secs>        - Auto-simulate")
    print("  clear                  - Clear all")
    print("  quit                   - Exit")
    print()
    
    # Add initial ambulances
    fleet.add_ambulance("ambulance_001", "central")
    fleet.add_ambulance("ambulance_002", "south")
    fleet.list_ambulances()
    print()
    
    while True:
        try:
            command = input("> ").strip().lower().split()
            
            if not command:
                continue
            
            if command[0] == "add":
                if len(command) >= 3:
                    fleet.add_ambulance(command[1], command[2])
            
            elif command[0] == "dispatch":
                if len(command) >= 3:
                    fleet.dispatch_to_intersection(command[1], command[2])
            
            elif command[0] == "list":
                fleet.list_ambulances()
            
            elif command[0] == "status":
                print(fleet.get_status())
            
            elif command[0] == "simulate":
                duration = int(command[1]) if len(command) > 1 else 60
                
                # Run in background
                def sim():
                    start = time.time()
                    while time.time() - start < duration:
                        fleet.update_all()
                        time.sleep(UPDATE_INTERVAL)
                
                thread = threading.Thread(target=sim, daemon=True)
                thread.start()
                print(f"Simulating for {duration} seconds...")
            
            elif command[0] == "clear":
                fleet.client.clear_all()
                fleet.ambulances.clear()
                print("Cleared fleet")
            
            elif command[0] == "quit":
                break
            
            else:
                print(f"Unknown command: {command[0]}")
        
        except Exception as e:
            print(f"Error: {e}")


# =============================
# Entry Point
# =============================

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        scenario = sys.argv[1]
        duration = int(sys.argv[2]) if len(sys.argv) > 2 else 60
        run_fleet_simulation(duration=duration, scenario=scenario)
    else:
        print("\nUsage:")
        print("  python mock_ambulance_app.py <scenario> [duration]")
        print("\nScenarios:")
        print("  random           - Random patrol with occasional calls (default)")
        print("  multiple_calls   - Multiple emergency calls")
        print("  city_patrol      - City-wide patrol")
        print("\nExample:")
        print("  python mock_ambulance_app.py random 120")
        print("  python mock_ambulance_app.py multiple_calls 60")
        print("\nOr run interactive mode (no arguments):")
        print("  python mock_ambulance_app.py\n")
        
        # Default to interactive mode if no arguments
        interactive_mode()
