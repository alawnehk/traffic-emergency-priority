# Copilot Instructions for Traffic Emergency Priority Project

## Project Overview

This is a **SUMO (Simulation of Urban Mobility) traffic simulation** project implementing emergency vehicle priority at intersections. The system detects ambulances approaching intersections and dynamically changes traffic light phases to give them priority, measuring the impact on their delays.

## Architecture & Key Components

### Core Workflow: Dual Mode - SUMO Simulation or Real GPS

The system supports two operational modes:

#### Mode 1: SUMO Simulation (Original)
Uses **TraCI (Traffic Control Interface)** to communicate with SUMO in real-time:

```python
import traci
traci.start(["sumo-gui", "-n", "intersection.net.xml", "-r", "routes.xml"])
```

**Key concepts:**
- `intersection.net.xml`: Network topology (junctions, edges/roads, lanes, traffic light phases)
- `routes.xml`: Vehicle definitions and routes
- **TraCI API**: Real-time control & querying during simulation

#### Mode 2: Real GPS Data (New)
Integrates real-world GPS vehicle tracking:

```python
from gps_source import JSONFileGPSSource, GPSToLaneMapper
gps_source = JSONFileGPSSource("gps_data.json")
lane_mapper = GPSToLaneMapper(network_config)
vehicles = gps_source.get_vehicles()  # Real vehicle positions
```

**Key components:**
- `gps_source.py`: Abstract GPS data source with multiple implementations (JSON, CSV, API)
- `network_config.json`: Real-world intersection coordinates and lane definitions
- `gps_data.json` / `gps_data.csv`: Vehicle position feeds from GPS tracking systems

### File Purposes

| File | Purpose |
|------|---------|
| `emergency_priority.py` | **SUMO mode**: Detects ambulances via TraCI, sets green phases dynamically |
| `emergency_priority_gps.py` | **GPS mode**: Uses real GPS data instead of simulation |
| `gps_source.py` | **GPS abstraction**: Multiple GPS data source implementations (JSON, CSV, mock) |
| `network_config.json` | **Real-world network**: Intersection coordinates, lanes, traffic light configs |
| `gps_data.json` | **Sample GPS feed**: Example real-time vehicle positions (JSON format) |
| `gps_data.csv` | **Sample GPS feed**: Example real-time vehicle positions (CSV format) |
| `measure_delay.py` | **Experiment runner**: Compares ambulance stop-times WITH vs WITHOUT priority |
| `inspect_phases.py` | **Network debugging**: Lists all TLS phases, their durations and states |
| `inspect_junction_lanes.py` | **Network debugging**: Shows which lanes each traffic light controls |
| `test_tls.py` | **Sanity check**: Verifies traffic lights exist in network |

## Critical Patterns & Workflows

### Dynamic Lookahead Distance Configuration

The system calculates lookahead distance dynamically based on ambulance speed:

```python
BASE_LOOKAHEAD = 100.0      # Minimum distance in meters
SPEED_MULTIPLIER = 3.0      # Multiplier for speed (distance = BASE + speed * MULTIPLIER)
MIN_LOOKAHEAD = 50.0        # Minimum threshold
MAX_LOOKAHEAD = 200.0       # Maximum threshold

def calculate_lookahead_distance(speed):
    lookahead = BASE_LOOKAHEAD + (speed * SPEED_MULTIPLIER)
    return max(MIN_LOOKAHEAD, min(lookahead, MAX_LOOKAHEAD))
```

**Tuning tips:**
- Higher `SPEED_MULTIPLIER` → More aggressive early detection
- Adjust `BASE_LOOKAHEAD` for network density (highway vs urban)
- `MAX_LOOKAHEAD` prevents detection from being too aggressive

### Pattern 1: State Machine per Junction (Multi-Ambulance Support)

The `emergency_priority.py` uses a stateful dictionary tracking each junction (`JUNCTIONS`) with support for multiple simultaneous ambulances:

```python
JUNCTIONS = {
    "B1": {
        "normal_phase": 2,                    # Default green phase
        "rules": {
            "top1B1_0": {"phase": 0, "name": "NORTH"},  # Lane → phase mapping
            "A1B1_0": {"phase": 2, "name": "EAST"}
        },
        "lookahead_lanes": {                  # Predecessor lanes for lookahead detection
            "top1B1_0": ["top1B1"],
            "A1B1_0": ["A1B1"]
        },
        "active_emergencies": {},             # {lane: [ambulance_id_1, ambulance_id_2, ...]}
        "pending_emergencies": {},            # {lane: [approaching ambulances]}
        "priority_active": False,             # Is green currently set?
        "current_priority_lane": None         # Which lane has priority?
    }
}
```

**Key features:**
- `lookahead_lanes`: Maps controlled lanes to predecessor lanes for early detection
- `active_emergencies`: Tracks ambulances currently on controlled lanes
- `pending_emergencies`: Tracks ambulances approaching (on lookahead lanes)
- System prioritizes closest ambulance across both active and pending
- Activates traffic light when ambulance reaches lookahead distance threshold

**Add new junctions** by extending this dictionary with the same structure, adjusting `normal_phase`, `rules`, and `lookahead_lanes` per network topology.

### Pattern 2: Multi-Ambulance Detection with Lookahead & Priority Strategy

The system runs a 5-step loop supporting multiple simultaneous ambulances with early detection:

1. **Cleanup**: Remove ambulances that have exited the intersection
   ```python
   for lane, ambulances in cfg["active_emergencies"].items():
       still_present = [v for v in ambulances if v in vehicle_ids]
   ```

2. **Lookahead Detection**: Find ambulances on predecessor lanes approaching intersection
   ```python
   if current_lane == lookahead_lane:
       lookahead_dist = calculate_lookahead_distance(speed)
       if distance >= (lane_length - lookahead_dist):
           pending_emergencies[target_lane].append(vid)
   ```

3. **Direct Detection**: Find ambulances already on controlled lanes
   ```python
   for vid in vehicle_ids:
       if type=="ambulance" and lane in rules:
           active_emergencies[lane].append(vid)
   ```

4. **Priority Selection**: Find closest ambulance (both active and pending)
   ```python
   all_emergencies = {**active_emergencies, **pending_emergencies}
   closest_ambulance = max(all_emergencies, key=distance)
   ```

5. **Traffic Light Control**: Set green phase for the lane with the closest ambulance
   ```python
   if closest_ambulance:
       phase = cfg["rules"][closest_lane]["phase"]
       traci.trafficlight.setPhase(tls_id, phase)
   ```

**Key features:** 
- Detects ambulances before they reach the intersection based on speed
- Early activation gives traffic lights time to change
- Dynamically prioritizes closest ambulance (even if on different lanes)

### Pattern 3: Experiment Mode with Flags

`measure_delay.py` uses a global flag to toggle behavior:

```python
USE_PRIORITY = True  # Change to False for baseline measurements
```

**Always provide both modes** for A/B testing delays.

## Developer Workflows

### Mode Selection: SUMO vs GPS

Set `USE_GPS` flag to switch between modes:

```python
# emergency_priority_gps.py
USE_GPS = True              # GPS mode
GPS_SOURCE_TYPE = "mock"    # Options: "mock", "json", "csv"

# Or for SUMO mode:
# Run emergency_priority.py instead
```

### 1. Run GPS-Based System (Real Data)

```powershell
# With mock GPS data (testing)
python emergency_priority_gps.py

# Update GPS_SOURCE_TYPE in code to switch data sources:
# "mock"  - Generated test data
# "json"  - Real data from gps_data.json (e.g., GPS API export)
# "csv"   - Real data from gps_data.csv (e.g., GPS tracking export)
```

**Monitor output:**
- `⏱️  LOOKAHEAD` - Early detection from GPS data
- `🚑 LOCK` - Ambulance locked on specific lane
- `🚅 Priority early/direct` - Traffic light set for emergency
- `🚦 Resetting` - Return to normal when ambulance passes

### 2. Run SUMO-Based System (Simulation)

```powershell
# Original SUMO simulation mode
python emergency_priority.py

# GUI mode for visual feedback
# Headless mode for experiments
python measure_delay.py
```

### 3. Prepare Real GPS Data for Integration

**JSON Format** (`gps_data.json`):
```json
{
  "timestamp": "2026-01-26T12:34:56Z",
  "vehicles": [
    {
      "id": "ambulance_001",
      "lat": 48.2090,
      "lon": 16.3738,
      "speed": 15.5,
      "heading": 45,
      "type": "ambulance"
    }
  ]
}
```

**CSV Format** (`gps_data.csv`):
```csv
vehicle_id,latitude,longitude,speed,heading,type
ambulance_001,48.2090,16.3738,15.5,45,ambulance
```

### 4. Configure Real Network Topology

Edit `network_config.json` with your actual intersection coordinates:

```json
{
  "intersections": {
    "JUNCTION_ID": {
      "latitude": 48.2081,
      "longitude": 16.3738,
      "lanes": {
        "LANE_ID": {
          "latitude": 48.2090,
          "longitude": 16.3738,
          "length": 150.0
        }
      }
    }
  }
}
```

### 5. Custom GPS Data Source

Extend `GPSDataSource` for your GPS system:

```python
class MyGPSAPI(GPSDataSource):
    def get_vehicles(self):
        # Call your GPS API
        # Return dict of {vehicle_id: VehiclePosition}
        pass
    
    def is_connected(self):
        # Check API connectivity
        pass
```

### 6. Debugging GPS Integration

```powershell
# Test GPS source connectivity
python gps_source.py

# Check network configuration
python -c "import json; print(json.dumps(json.load(open('network_config.json')), indent=2))"
```

### Original Workflows

#### Run Network Inspection (SUMO Mode)

Before running SUMO simulations, verify your network:

```powershell
python inspect_phases.py           # See traffic light phases
python inspect_junction_lanes.py   # See controlled lanes
python test_tls.py                 # Sanity check
```

#### Compare Performance (SUMO Mode)

Edit `measure_delay.py`:
- Set `USE_PRIORITY = True`, run, note the `STOPPED time`
- Set `USE_PRIORITY = False`, run again
- Calculate improvement

## Integration Points & External Dependencies

### SUMO TraCI API Methods Used

| Operation | Method | Example |
|-----------|--------|---------|
| Get all vehicles | `traci.vehicle.getIDList()` | `vids = traci.vehicle.getIDList()` |
| Vehicle type | `traci.vehicle.getTypeID(vid)` | `if type == "ambulance"` |
| Vehicle position | `traci.vehicle.getLaneID(vid)` | `lane = traci.vehicle.getLaneID(vid)` |
| Vehicle speed | `traci.vehicle.getSpeed(vid)` | `speed < 0.1` checks stopped |
| Lane distance | `traci.vehicle.getLanePosition(vid)` | Position in lane (0 = start) |
| Set traffic light | `traci.trafficlight.setPhase(tls_id, phase)` | Control intersections |
| Get controlled lanes | `traci.trafficlight.getControlledLanes(tls_id)` | Map lanes to TLS |
| Get all TLS | `traci.trafficlight.getIDList()` | List all traffic lights |
| Get phase logic | `traci.trafficlight.getAllProgramLogics(tls_id)` | Phase durations & states |

### Network File Dependencies

- **intersection.net.xml**: Defines junctions (TLS IDs), edges, lanes, and traffic light programs
- **routes.xml**: Defines vehicle types (cars, ambulances) and their routes through edges

**Modify these in SUMO netedit GUI** or manually edit the XML (junction/phase definitions must match `JUNCTIONS` dict in code).

## Project-Specific Conventions

1. **Lane naming**: Format is `SOURCE_JUNCTION_TARGET_LANEindex`, e.g., `top1B1_0` (lane 0 from junction "top1" to "B1")
2. **Phase mapping**: Map each controlled lane to its green phase number in the `rules` dict
3. **Comments in Arabic**: Codebase uses Arabic labels for readability (e.g., "🚑" emoji for ambulance, "تعريف التقاطعات" = "Define junctions")
4. **Simulation step**: Loop uses `traci.simulationStep()` + `time.sleep(0.05-0.1)` for real-time speed control
5. **Measurement criterion**: Ambulance "stopped" if `speed < 0.1 m/s`; times measured until vehicle leaves the intersection

## Quick Tips for New Contributors

- **Add junction**: Edit `JUNCTIONS` dict in `emergency_priority.py`, match junction ID and lane names to network
- **Debug phase assignment**: Run `inspect_phases.py` to confirm phase numbers match your mapping
- **Experiment with priority**: Use `measure_delay.py` flag and compare outputs
- **Headless runs**: Use `"sumo"` instead of `"sumo-gui"` for faster experiments
- **Simulation time control**: Adjust `time.sleep()` value; smaller = faster real-time speed
