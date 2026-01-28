"""
Emergency Scenarios - Realistic simulation scenarios for ambulance response

Pre-built scenarios that simulate real-world emergency situations:
- Traffic accidents
- Medical emergencies
- Multiple simultaneous calls
- Rush hour patterns
- Night shifts
"""

import time
import random
from mock_ambulance_app import AmbulanceFleet, INTERSECTIONS, STATIONS

# =============================
# Scenario Builders
# =============================

class EmergencyScenario:
    """Base class for emergency scenarios"""
    
    def __init__(self, name: str, description: str, duration: int = 120):
        self.name = name
        self.description = description
        self.duration = duration
        self.fleet = None
        self.events = []  # Scheduled events (time, action)
    
    def add_event(self, time_sec: int, action):
        """Schedule an event"""
        self.events.append((time_sec, action))
    
    def setup(self, fleet: AmbulanceFleet):
        """Setup scenario fleet"""
        self.fleet = fleet
    
    def run(self):
        """Run scenario"""
        print("\n" + "=" * 80)
        print(f"SCENARIO: {self.name}")
        print("=" * 80)
        print(f"Description: {self.description}")
        print(f"Duration: {self.duration} seconds\n")
        
        start_time = time.time()
        iteration = 0
        event_index = 0
        
        try:
            while time.time() - start_time < self.duration:
                current_time = int(time.time() - start_time)
                iteration += 1
                
                # Execute scheduled events
                while event_index < len(self.events) and self.events[event_index][0] <= current_time:
                    event_time, action = self.events[event_index]
                    # Check if action is a function or string
                    if callable(action):
                        print(f"\n⏰ [T+{event_time}s] Executing dispatch...")
                        action()  # Execute the function
                    else:
                        print(f"\n⏰ [T+{event_time}s] {action}")
                    event_index += 1
                
                # Update fleet
                self.fleet.update_all()
                
                # Print status every 5 iterations
                if iteration % 5 == 0:
                    print(f"[T+{current_time}s] {self.fleet.get_status()}")
                
                time.sleep(0.5)
            
            print(f"\n✅ Scenario complete")
        
        except KeyboardInterrupt:
            print(f"\n⚠️  Scenario interrupted")


# =============================
# Scenario 1: Traffic Accident
# =============================

class TrafficAccidentScenario(EmergencyScenario):
    """Single traffic accident on Ringstrasse"""
    
    def __init__(self):
        super().__init__(
            name="Traffic Accident",
            description="Single traffic accident on Ringstrasse requiring one ambulance",
            duration=120
        )
    
    def setup(self, fleet: AmbulanceFleet):
        super().setup(fleet)
        
        # Add one ambulance at central station
        fleet.add_ambulance("ambulance_001", "central")
        
        # Event: Emergency call at T+5s
        def call_event():
            fleet.dispatch_to_intersection("ambulance_001", "ringstrasse")
        
        self.add_event(5, "Emergency call: Traffic accident at Ringstrasse")
        self.add_event(5, call_event)
        
        # Event: Ambulance returns to station at T+90s
        def return_event():
            fleet.ambulances["ambulance_001"].status = "idle"
            fleet.ambulances["ambulance_001"].destination = STATIONS["central"]
        
        self.add_event(90, "Ambulance returns to station")
        self.add_event(90, return_event)


# =============================
# Scenario 2: Multiple Calls
# =============================

class MultipleCallsScenario(EmergencyScenario):
    """Multiple emergency calls in quick succession"""
    
    def __init__(self):
        super().__init__(
            name="Multiple Emergency Calls",
            description="Three separate emergency calls within 30 seconds",
            duration=150
        )
    
    def setup(self, fleet: AmbulanceFleet):
        super().setup(fleet)
        
        # Add ambulances at different stations
        fleet.add_ambulance("ambulance_001", "central")
        fleet.add_ambulance("ambulance_002", "south")
        fleet.add_ambulance("ambulance_003", "north")
        
        # Event: First call at T+10s
        def call1():
            fleet.dispatch_to_intersection("ambulance_001", "stephansplatz")
        
        self.add_event(10, "Emergency call #1: Medical emergency at Stephansplatz")
        self.add_event(10, call1)
        
        # Event: Second call at T+25s
        def call2():
            fleet.dispatch_to_intersection("ambulance_002", "graben")
        
        self.add_event(25, "Emergency call #2: Heart attack at Graben")
        self.add_event(25, call2)
        
        # Event: Third call at T+40s
        def call3():
            fleet.dispatch_to_intersection("ambulance_003", "hofburg")
        
        self.add_event(40, "Emergency call #3: Accident at Hofburg")
        self.add_event(40, call3)


# =============================
# Scenario 3: Rush Hour
# =============================

class RushHourScenario(EmergencyScenario):
    """Busy rush hour with continuous calls"""
    
    def __init__(self):
        super().__init__(
            name="Rush Hour Traffic",
            description="Heavy traffic with multiple calls during rush hour",
            duration=180
        )
    
    def setup(self, fleet: AmbulanceFleet):
        super().setup(fleet)
        
        # Add 5 ambulances
        for i in range(1, 6):
            station = ["central", "south", "north", "central", "south"][i-1]
            fleet.add_ambulance(f"ambulance_{i:03d}", station)
        
        # Generate random calls every 15-20 seconds
        intersections = list(INTERSECTIONS.keys())
        
        for t in range(15, self.duration, random.randint(15, 20)):
            ambulance_id = random.choice(list(fleet.ambulances.keys()))
            intersection = random.choice(intersections)
            
            def make_call(ambu_id, inter):
                ambu = fleet.ambulances.get(ambu_id)
                if ambu and ambu.status == "idle":
                    fleet.dispatch_to_intersection(ambu_id, inter)
            
            self.add_event(
                t,
                f"Emergency call: {intersection.capitalize()}"
            )
            # Use lambda properly
            self.add_event(t, (lambda a=ambulance_id, i=intersection: make_call(a, i)))


# =============================
# Scenario 4: Major Incident
# =============================

class MajorIncidentScenario(EmergencyScenario):
    """Major incident requiring multiple ambulances"""
    
    def __init__(self):
        super().__init__(
            name="Major Incident",
            description="Large-scale incident at Stephansplatz requiring 4 ambulances",
            duration=180
        )
    
    def setup(self, fleet: AmbulanceFleet):
        super().setup(fleet)
        
        # Add 4 ambulances
        fleet.add_ambulance("ambulance_001", "central")
        fleet.add_ambulance("ambulance_002", "central")
        fleet.add_ambulance("ambulance_003", "south")
        fleet.add_ambulance("ambulance_004", "north")
        
        # Event: Major incident call at T+10s
        def dispatch_all():
            for ambu_id in ["ambulance_001", "ambulance_002", "ambulance_003", "ambulance_004"]:
                fleet.dispatch_to_intersection(ambu_id, "stephansplatz")
        
        self.add_event(10, "🚨 MAJOR INCIDENT: Mass casualty event at Stephansplatz")
        self.add_event(10, "Dispatching all available ambulances")
        self.add_event(10, dispatch_all)
        
        # Event: Additional support at T+30s
        self.add_event(30, "First ambulance on scene, situation assessed")
        self.add_event(30, "Requesting additional fire department support")
        
        # Event: Last ambulance at scene at T+80s
        self.add_event(80, "All ambulances on scene")


# =============================
# Scenario 5: Night Shift
# =============================

class NightShiftScenario(EmergencyScenario):
    """Quieter night shift with occasional calls"""
    
    def __init__(self):
        super().__init__(
            name="Night Shift",
            description="Calm night with reduced emergency calls",
            duration=120
        )
    
    def setup(self, fleet: AmbulanceFleet):
        super().setup(fleet)
        
        # Add 2 ambulances for night shift
        fleet.add_ambulance("ambulance_night_01", "central")
        fleet.add_ambulance("ambulance_night_02", "south")
        
        # Sparse calls during night
        self.add_event(15, "Late night emergency: Medical call at Graben")
        self.add_event(15, (lambda: fleet.dispatch_to_intersection("ambulance_night_01", "graben")))
        
        self.add_event(70, "Another call: Accident at Hofburg")
        self.add_event(70, (lambda: fleet.dispatch_to_intersection("ambulance_night_02", "hofburg")))


# =============================
# Scenario 6: Hospital Transfer
# =============================

class HospitalTransferScenario(EmergencyScenario):
    """Multiple hospital transfers between clinics"""
    
    def __init__(self):
        super().__init__(
            name="Hospital Transfers",
            description="Multiple patient transfers between hospitals",
            duration=150
        )
    
    def setup(self, fleet: AmbulanceFleet):
        super().setup(fleet)
        
        # Add 3 ambulances
        fleet.add_ambulance("transfer_01", "central")
        fleet.add_ambulance("transfer_02", "central")
        fleet.add_ambulance("transfer_03", "south")
        
        # Non-emergency transfers
        self.add_event(5, "Patient transfer 1: Pickup from Stephansplatz clinic")
        self.add_event(5, (lambda: fleet.dispatch_to_intersection("transfer_01", "stephansplatz")))
        
        self.add_event(40, "Patient transfer 2: Pickup from Hofburg medical center")
        self.add_event(40, (lambda: fleet.dispatch_to_intersection("transfer_02", "hofburg")))
        
        self.add_event(75, "Patient transfer 3: Pickup from Graben clinic")
        self.add_event(75, (lambda: fleet.dispatch_to_intersection("transfer_03", "graben")))


# =============================
# Scenario Launcher
# =============================

def run_scenario_by_name(scenario_name: str):
    """Run scenario by name"""
    
    scenarios = {
        "accident": TrafficAccidentScenario,
        "multiple": MultipleCallsScenario,
        "rush": RushHourScenario,
        "major": MajorIncidentScenario,
        "night": NightShiftScenario,
        "transfer": HospitalTransferScenario
    }
    
    if scenario_name not in scenarios:
        print(f"Unknown scenario: {scenario_name}")
        print(f"Available: {', '.join(scenarios.keys())}")
        return
    
    # Create scenario
    scenario_class = scenarios[scenario_name]
    scenario = scenario_class()
    
    # Create fleet
    fleet = AmbulanceFleet()
    
    # Check API
    if not fleet.client.health_check():
        print("❌ Cannot connect to API server!")
        print("   Start with: python gps_api_server.py")
        return
    
    print("✅ Connected to API server")
    
    # Setup and run
    scenario.setup(fleet)
    scenario.run()
    
    print("\n" + "=" * 80)
    print("FINAL FLEET STATUS")
    print("=" * 80)
    fleet.list_ambulances()
    print("=" * 80)


def list_scenarios():
    """List available scenarios"""
    
    scenarios = {
        "accident": ("Traffic Accident", "Single traffic accident on Ringstrasse"),
        "multiple": ("Multiple Calls", "Three emergency calls within 30 seconds"),
        "rush": ("Rush Hour Traffic", "Heavy traffic with continuous calls"),
        "major": ("Major Incident", "Large-scale incident requiring 4 ambulances"),
        "night": ("Night Shift", "Calm night with occasional calls"),
        "transfer": ("Hospital Transfers", "Multiple patient transfers between clinics")
    }
    
    print("\nAvailable Emergency Scenarios:")
    print("-" * 80)
    
    for key, (name, desc) in scenarios.items():
        print(f"  {key:10} - {name:25} ({desc})")
    
    print("-" * 80)
    print("\nUsage: python emergency_scenarios.py <scenario_name>")
    print("Example: python emergency_scenarios.py accident\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        run_scenario_by_name(sys.argv[1])
    else:
        list_scenarios()
