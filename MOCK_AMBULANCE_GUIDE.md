# Mock Ambulance Application - Complete Guide

## Overview

The Mock Ambulance Application simulates realistic ambulance movement and dispatching, sending real GPS coordinates to your emergency priority system. Perfect for testing without actual ambulances!

## Features

✅ **Realistic Movement**
- Haversine distance calculations
- Speed variations based on traffic
- Heading/bearing changes
- Multiple ambulances simultaneously

✅ **Emergency Scenarios**
- Traffic accidents
- Multiple simultaneous calls
- Rush hour patterns
- Night shift operations
- Hospital transfers
- Major incidents

✅ **Vienna-Specific**
- Real Vienna city coordinates
- Key intersections (Stephansplatz, Graben, Hofburg, Ringstrasse)
- Ambulance stations
- Realistic travel distances

## Quick Start

### Prerequisites

Make sure API server is running:

```powershell
# Terminal 1: Start API
python gps_api_server.py
```

### Mode 1: Automated Scenarios

Run pre-built scenario:

```powershell
# Terminal 2: Run scenario
python emergency_scenarios.py accident
```

Available scenarios:
- `accident` - Single traffic accident
- `multiple` - Three calls in rapid succession
- `rush` - Rush hour with many calls
- `major` - Major incident with 4 ambulances
- `night` - Quiet night shift
- `transfer` - Hospital transfers

### Mode 2: Interactive Control

```powershell
python mock_ambulance_app.py
```

Commands:
```
add <id> <station>        - Add ambulance
dispatch <id> <inter>     - Send to intersection
list                      - Show all ambulances
status                    - Fleet summary
simulate <seconds>        - Auto-run
clear                     - Clear all vehicles
quit                      - Exit
```

**Stations:** central, south, north
**Intersections:** stephansplatz, graben, hofburg, ringstrasse

### Mode 3: Command Line Scenarios

```powershell
# Random scenario, 60 seconds
python mock_ambulance_app.py random 60

# Multiple calls scenario, 120 seconds
python mock_ambulance_app.py multiple_calls 120

# City patrol scenario, 90 seconds
python mock_ambulance_app.py city_patrol 90
```

## Ambulance States

| State | Symbol | Meaning |
|-------|--------|---------|
| idle | 🅿️ | Parked at station |
| responding | 🚑 | En route to emergency |
| on_scene | 🏥 | At emergency location |

## Speed Profiles

| Profile | Range | Use Case |
|---------|-------|----------|
| idle | 0-1 m/s | Parked or slow moving |
| normal | 10-15 m/s | Regular traffic (36-54 km/h) |
| responding | 15-25 m/s | Emergency response (54-90 km/h) |
| on_scene | 0-2 m/s | Treating patient |

## Example: Interactive Session

### Step 1: Start App

```powershell
python mock_ambulance_app.py
```

### Step 2: Add Ambulances

```
> add ambulance_001 central
✅ Added ambulance_001 at Central Station

> add ambulance_002 south
✅ Added ambulance_002 at South Station

> list
🅿️ ambulance_001     | Status: idle       | Speed:   0.0 m/s | Pos: (48.2081, 16.3738)
🅿️ ambulance_002     | Status: idle       | Speed:   0.0 m/s | Pos: (48.1950, 16.3700)
```

### Step 3: Dispatch

```
> dispatch ambulance_001 stephansplatz
📞 Dispatching ambulance_001 to Stephansplatz
   Distance: 56m, ETA: 3s

> dispatch ambulance_002 graben
📞 Dispatching ambulance_002 to Graben
   Distance: 3214m, ETA: 161s
```

### Step 4: Monitor

```
> status
Fleet: 2 | Idle: 0 | Responding: 2 | On Scene: 0 | Elapsed: 25s

> list
🚑 ambulance_001     | Status: responding | Speed:  21.3 m/s | Pos: (48.2082, 16.3739)
🚑 ambulance_002     | Status: responding | Speed:  18.5 m/s | Pos: (48.1975, 16.3720)
```

## Example: Running Accident Scenario

```powershell
python emergency_scenarios.py accident
```

Output:

```
================================================================================
SCENARIO: Traffic Accident
================================================================================
Description: Single traffic accident on Ringstrasse requiring one ambulance
Duration: 120 seconds

✅ Added ambulance_001 at Central Station
✅ Connected to API server

Ambulance Fleet Status:
---
🅿️ ambulance_001     | Status: idle       | Speed:   0.0 m/s | Pos: (48.2081, 16.3738)
---

⏰ [T+5s] Emergency call: Traffic accident at Ringstrasse
📞 Dispatching ambulance_001 to Ringstrasse
   Distance: 325m, ETA: 16s

[T+5s] Fleet: 1 | Idle: 0 | Responding: 1 | On Scene: 0 | Elapsed: 5s
[T+10s] Fleet: 1 | Idle: 0 | Responding: 1 | On Scene: 0 | Elapsed: 10s
[T+20s] Fleet: 1 | Idle: 0 | Responding: 0 | On Scene: 1 | Elapsed: 20s
🏥 ambulance_001: Arrived at scene

[T+90s] Ambulance returns to station
[T+90s] Fleet: 1 | Idle: 1 | Responding: 0 | On Scene: 0 | Elapsed: 90s
```

## Anatomy of Ambulance Data

The app sends this data to the API every second:

```json
{
  "vehicle_id": "ambulance_001",
  "latitude": 48.2090,
  "longitude": 16.3738,
  "speed": 18.5,
  "heading": 45.0,
  "type": "ambulance",
  "status": "responding"
}
```

**Fields:**
- `vehicle_id`: Unique identifier
- `latitude`/`longitude`: WGS84 coordinates
- `speed`: Meters per second
- `heading`: Direction 0-360 degrees
- `type`: Always "ambulance"
- `status`: idle, responding, or on_scene

## Integration with Priority System

### Setup (3 Terminals)

**Terminal 1: API Server**
```powershell
python gps_api_server.py
```

**Terminal 2: Mock Ambulances**
```powershell
python emergency_scenarios.py accident
```

**Terminal 3: Priority System**
```powershell
python emergency_priority_api_mode.py
```

### Expected Output

Priority system will show:

```
⏱️  LOOKAHEAD: accident - ambulance_001 approaching (285m, lookahead: 95m)
🚑 PRIORITY NEAR: B1 - ambulance_001 (45.3m away, speed: 18.5 m/s)
🚦 RESET: B1 to normal (priority was active for 25.3s)
```

## Customization

### Create Custom Scenario

```python
# my_scenario.py
from emergency_scenarios import EmergencyScenario, AmbulanceFleet

class MyScenario(EmergencyScenario):
    def __init__(self):
        super().__init__(
            name="My Custom Scenario",
            description="My custom emergency scenario",
            duration=120
        )
    
    def setup(self, fleet):
        super().setup(fleet)
        
        # Add ambulances
        fleet.add_ambulance("ambulance_001", "central")
        
        # Schedule events
        def my_action():
            fleet.dispatch_to_intersection("ambulance_001", "stephansplatz")
        
        self.add_event(10, "My emergency event")
        self.add_event(10, my_action)

# Run it
if __name__ == "__main__":
    fleet = AmbulanceFleet()
    scenario = MyScenario()
    scenario.setup(fleet)
    scenario.run()
```

### Add Custom Intersection

Edit `mock_ambulance_app.py`:

```python
INTERSECTIONS = {
    "my_location": {
        "lat": 48.2100,
        "lon": 16.3750,
        "name": "My Location"
    },
    # ... existing
}
```

### Change Speed Profiles

Edit `mock_ambulance_app.py`:

```python
SPEED_PROFILES = {
    "responding": {"min": 20.0, "max": 30.0},  # Faster ambulances
    # ... other profiles
}
```

## Performance

### CPU Usage
- 1-3 ambulances: <1%
- 5-10 ambulances: 2-5%
- 20+ ambulances: 5-15%

### Network
- ~1 KB per ambulance per update
- 1 Hz update rate = 1 KB/s per ambulance
- 10 ambulances = 10 KB/s

## Troubleshooting

### API Connection Error

**Problem:** "Cannot connect to API server"

**Solution:**
1. Verify API is running: `python gps_api_server.py`
2. Check port 5000 is not blocked
3. Verify URL in mock_ambulance_app.py: `API_SERVER = "http://localhost:5000"`

### Ambulances Not Moving

**Problem:** All ambulances stay at initial position

**Solution:**
1. Use `dispatch` command to send ambulance
2. Or run a scenario (handles dispatching automatically)
3. Check `status` to verify state changes

### No Data in API

**Problem:** Priority system doesn't see ambulances

**Solution:**
1. Verify app is running (check output shows updates)
2. Check API: `curl http://localhost:5000/api/vehicles`
3. Confirm ambulances are in "responding" state

## Advanced Usage

### Batch Testing Multiple Scenarios

```python
from emergency_scenarios import *

scenarios = [
    TrafficAccidentScenario(),
    MultipleCallsScenario(),
    RushHourScenario()
]

for scenario in scenarios:
    fleet = AmbulanceFleet()
    scenario.setup(fleet)
    scenario.run()
    time.sleep(10)  # Pause between scenarios
```

### Performance Load Test

```python
fleet = AmbulanceFleet()

# Add 50 ambulances
for i in range(50):
    station = ["central", "south", "north"][i % 3]
    fleet.add_ambulance(f"ambulance_{i:03d}", station)

# Dispatch most of them
for ambu_id in fleet.ambulances:
    fleet.dispatch_to_intersection(
        ambu_id,
        random.choice(list(INTERSECTIONS.keys()))
    )

# Run for 60 seconds
start = time.time()
while time.time() - start < 60:
    fleet.update_all()
    time.sleep(0.5)
```

## Data Collection for Testing

Save ambulance data for replay:

```python
import json

# During simulation
data_log = []

for ambulance in fleet.ambulances.values():
    data_log.append({
        "time": datetime.now().isoformat(),
        "ambulance": ambulance.to_dict()
    })

# Save to file
with open("ambulance_data.json", "w") as f:
    json.dump(data_log, f, indent=2)
```

## Real-World Comparison

### Simulator vs Reality

| Aspect | Simulator | Reality |
|--------|-----------|---------|
| Movement | Realistic Haversine | Real vehicle GPS |
| Speed | 10-25 m/s range | Varies by traffic |
| Acceleration | Instant changes | Gradual |
| Traffic influence | Random variation | Real-time data |
| Latency | <10ms | 1-5s typical |

## Common Patterns

### Rush Hour with 10 Ambulances

```powershell
# Modify emergency_scenarios.py to create 10 ambulances
# Then run:
python emergency_scenarios.py rush
```

### Continuous All-Day Simulation

```powershell
# Run night shift (120s) → rush hour (180s) → night again
python emergency_scenarios.py night
# ... after 120s
python emergency_scenarios.py rush
# ... continues
```

### A/B Testing Priority Algorithm

```powershell
# Terminal 1: API
python gps_api_server.py

# Terminal 2: Mock ambulances (repeatable scenario)
python emergency_scenarios.py accident

# Terminal 3a: Priority system V1
python emergency_priority.py

# Compare results, then:
# Terminal 3b: Priority system V2
python emergency_priority_api_mode.py
```

## Support Files

- `mock_ambulance_app.py` - Main application
- `emergency_scenarios.py` - Pre-built scenarios
- `gps_api_client.py` - API communication
- `gps_api_server.py` - API server

## Next Steps

1. ✅ Start API server
2. ✅ Run scenario: `python emergency_scenarios.py accident`
3. ✅ Monitor with priority system: `python emergency_priority_api_mode.py`
4. ✅ Watch ambulances and priority detection in real-time
5. ✅ Create custom scenarios for your testing

## Summary

**Mock Ambulance System provides:**
- ✅ Realistic ambulance movement simulation
- ✅ 6 pre-built emergency scenarios
- ✅ Vienna city-specific coordinates
- ✅ Interactive control mode
- ✅ Integration with priority system
- ✅ Comprehensive testing capability

**Perfect for developing and testing emergency vehicle priority systems!**

