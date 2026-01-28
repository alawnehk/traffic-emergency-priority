# SUMO-GPS Hybrid System Guide

## Overview

The hybrid SUMO-GPS system runs a realistic SUMO traffic simulation while treating vehicles as if they're reporting real GPS coordinates. This allows you to:

- ✅ Test GPS-based algorithms within SUMO's physics simulation
- ✅ Debug emergency priority logic with realistic traffic
- ✅ Compare SUMO-native vs GPS-based detection methods
- ✅ Develop without needing actual GPS hardware

## How It Works

### 1. **SUMO Provides Vehicle Movement**
- SUMO simulates realistic traffic physics
- Vehicles follow routes and stop at red lights
- All movement is deterministic and reproducible

### 2. **Coordinate Conversion**
- Every SUMO (x, y) coordinate is converted to GPS (latitude, longitude)
- Conversion is centered on a real-world location (default: Vienna Stephansplatz)
- Uses conversion factors for latitude/longitude → meters at that location

### 3. **GPS-Based Detection**
- System reads SUMO vehicle positions
- Converts to GPS coordinates
- Calculates distances using Haversine formula (same as real GPS)
- Detects ambulances with lookahead (speed-aware: 50-200m)

### 4. **Traffic Light Control**
- Sets green phases for approaching ambulances
- Same logic as pure GPS system
- Uses SUMO TraCI to control traffic lights

## Configuration

### Step 1: Configure Coordinate System

Edit `emergency_priority_hybrid.py`, section "SUMO to GPS Coordinate Conversion":

```python
SUMO_TO_GPS_CONFIG = {
    "center_lat": 48.2081,           # Your intersection latitude
    "center_lon": 16.3738,           # Your intersection longitude
    "meters_per_degree_lat": 111000, # ~111km per degree (constant)
    "meters_per_degree_lon": 73500   # Varies by latitude - adjust for your location
}
```

**For different locations:**

| City | Latitude | Longitude | m/deg_lon |
|------|----------|-----------|-----------|
| Vienna | 48.2081 | 16.3738 | 73500 |
| Berlin | 52.5200 | 13.4050 | 70800 |
| Paris | 48.8566 | 2.3522 | 76700 |
| Madrid | 40.4168 | -3.7038 | 85500 |
| Equator | 0.0000 | any | 111000 |

To calculate `meters_per_degree_lon` for your latitude:
```
meters_per_degree_lon = 111000 * cos(latitude_in_radians)
```

### Step 2: Define Lane GPS Coordinates

Edit section "Lane GPS Definitions". Map each SUMO lane to GPS coordinates:

```python
LANES_GPS = {
    "top1B1_0": {
        "start_gps": GPSCoordinate(48.2100, 16.3738),  # Lane start
        "end_gps": GPSCoordinate(48.2081, 16.3738),    # Intersection
        "length": 200.0
    },
    "A1B1_0": {
        "start_gps": GPSCoordinate(48.2081, 16.3700),
        "end_gps": GPSCoordinate(48.2081, 16.3738),
        "length": 150.0
    }
}
```

**How to fill this in:**

1. Get lane names from SUMO (run `inspect_junction_lanes.py`)
2. Estimate GPS start/end points around your intersection
3. Set `length` to actual lane length (in meters) - must match SUMO

**Helper:** If you have SUMO coordinates, convert them:
```python
from emergency_priority_hybrid import converter, GPSCoordinate

# SUMO coordinates from netedit
sumo_x, sumo_y = 100.0, 250.0
gps_coord = converter.sumo_to_gps(sumo_x, sumo_y)
print(f"GPS: {gps_coord.latitude}, {gps_coord.longitude}")
```

### Step 3: Configure Junctions

Same as `emergency_priority.py` - map lanes to traffic light phases:

```python
JUNCTIONS = {
    "B1": {
        "normal_phase": 2,
        "rules": {
            "top1B1_0": { "phase": 0, "name": "NORTH" },
            "A1B1_0":   { "phase": 2, "name": "EAST"  }
        },
        "lookahead_lanes": {
            "top1B1_0": ["top1B1"],    # Predecessor lanes
            "A1B1_0": ["A1B1"]
        },
        # ... rest auto-initialized
    }
}
```

### Step 4: Tune Lookahead Distance

```python
BASE_LOOKAHEAD = 100.0      # Increase for highway, decrease for urban
SPEED_MULTIPLIER = 3.0      # Higher = more aggressive early detection
MIN_LOOKAHEAD = 50.0        # Minimum detection range
MAX_LOOKAHEAD = 200.0       # Maximum detection range
```

**Tuning Guide:**
- City traffic (0-50 km/h): BASE=80-100, SPEED_MULTIPLIER=2-3
- Highway (50-130 km/h): BASE=150-200, SPEED_MULTIPLIER=4-5
- More sensitive: Increase SPEED_MULTIPLIER to 4-5
- Less sensitive: Decrease to 1.5-2.0

## Running the Hybrid System

```powershell
# Start SUMO simulation with GPS detection
python emergency_priority_hybrid.py
```

Watch the SUMO GUI and check console output:

```
⏱️  LOOKAHEAD: Ambulance ambulance0 detected approaching top1B1_0 (distance: 185.3m, lookahead: 95.0m)
🚑 LOCK: Ambulance ambulance0 on controlled lane top1B1_0
🚅 Priority direct: ambulance0 on top1B1_0 (distance: 45.2m) → phase 0
```

## Output Messages Explained

| Message | Meaning |
|---------|---------|
| `⏱️  LOOKAHEAD` | Ambulance detected on predecessor lane (early detection) |
| `🚑 LOCK` | Ambulance reached controlled intersection lane |
| `🚅 Priority direct` | Traffic light set to green for ambulance |
| `🚦 Resetting` | Ambulance left, traffic light back to normal |

## Debugging

### Check Coordinate Conversion

```python
# Test conversion at bottom of file
converter = SUMOToGPSConverter(SUMO_TO_GPS_CONFIG)

# SUMO to GPS
gps = converter.sumo_to_gps(0, 0)
print(f"SUMO (0,0) → GPS ({gps.latitude}, {gps.longitude})")

# GPS to SUMO
sumo_x, sumo_y = converter.gps_to_sumo(48.2081, 16.3738)
print(f"GPS center → SUMO ({sumo_x}, {sumo_y})")
```

### Check Distance Calculation

```python
from emergency_priority_hybrid import GPSCoordinate

p1 = GPSCoordinate(48.2081, 16.3738)
p2 = GPSCoordinate(48.2100, 16.3738)
distance = p1.distance_to(p2)
print(f"Distance: {distance:.1f} meters")
```

Should show ~2111 meters for this example.

### Verify Lane Configuration

Add this to main loop to print vehicle GPS positions:

```python
if simulation_step % 10 == 0:  # Every 10 steps
    for vid in vehicle_ids:
        lane = traci.vehicle.getLaneID(vid)
        sumo_x, sumo_y = traci.vehicle.getPosition(vid)
        gps = converter.sumo_to_gps(sumo_x, sumo_y)
        print(f"{vid}: lane={lane}, GPS=({gps.latitude:.4f}, {gps.longitude:.4f})")
```

## Differences from Original Systems

### vs. `emergency_priority.py` (Pure SUMO)
- ✅ Uses GPS-based lookahead (Haversine distance) instead of lane-based lookahead
- ✅ Can test GPS algorithm with SUMO physics
- ❌ Slightly more computational overhead (Haversine calculations)

### vs. `emergency_priority_gps.py` (Pure GPS)
- ✅ Uses SUMO's realistic vehicle movement physics
- ✅ Deterministic: Same input → Same output (good for testing)
- ✅ Can visualize in SUMO GUI
- ❌ Uses simulated GPS (not real GPS data)

## Use Cases

1. **Algorithm Development**: Test new GPS-based detection without hardware
2. **Parameter Tuning**: Safely adjust SPEED_MULTIPLIER and lookahead ranges
3. **Performance Testing**: Measure ambulance delays with realistic traffic
4. **Comparison Testing**: Run same scenario in all 3 modes (pure SUMO, pure GPS, hybrid)
5. **Integration Testing**: Verify lane definitions before deploying to real GPS

## Next Steps

1. ✅ Set your city's GPS center coordinates
2. ✅ Define lane GPS coordinates for your junctions
3. ✅ Configure junction rules (phases and lookahead lanes)
4. ✅ Run hybrid system and verify lookahead detection
5. ✅ Compare emergency delays with `measure_delay.py` (adapted for hybrid)
6. ✅ Deploy real GPS data to `emergency_priority_gps.py`

## Troubleshooting

**Problem: No lookahead detection**
- Check `LANES_GPS` defines predecessor lanes correctly
- Verify `lookahead_lanes` in JUNCTIONS config
- Increase `MAX_LOOKAHEAD` to 300+

**Problem: Wrong phase activated**
- Verify lane names in `rules` match SUMO exactly
- Run `inspect_phases.py` to confirm phase numbers
- Check `start_gps` vs `end_gps` coordinates

**Problem: Distance calculations seem wrong**
- Verify `center_lat` and `center_lon` 
- Check `meters_per_degree_lon` for your latitude
- Test with debug prints as shown above

## Advanced: Custom Distance Metric

Replace Haversine with custom metric in `GPSCoordinate.distance_to()`:

```python
def distance_to(self, other: 'GPSCoordinate') -> float:
    """Use Manhattan distance instead of Haversine"""
    delta_lat = abs(self.latitude - other.latitude) * 111000
    delta_lon = abs(self.longitude - other.longitude) * 73500
    return delta_lat + delta_lon  # Manhattan
```

This is faster but less accurate than Haversine.

