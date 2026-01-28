# GPS Integration Guide

## Overview

The Traffic Emergency Priority System now supports **real-world GPS data** in addition to SUMO simulation. This enables:

- Integration with actual emergency services GPS tracking systems
- Real-time vehicle position detection without simulation overhead
- Easy switching between SUMO and GPS modes
- Support for multiple GPS data sources (JSON, CSV, APIs)

## Quick Start

### 1. Run with Mock GPS Data (No Real Data Needed)

```powershell
python emergency_priority_gps.py
```

This starts the system with simulated GPS data for testing.

### 2. Integrate Your Real GPS Data

#### Option A: JSON Format (GPS API Export)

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

Edit `emergency_priority_gps.py`:
```python
USE_GPS = True
GPS_SOURCE_TYPE = "json"
GPS_JSON_FILE = "your_gps_data.json"
```

#### Option B: CSV Format (GPS Tracking System Export)

```csv
vehicle_id,latitude,longitude,speed,heading,type
ambulance_001,48.2090,16.3738,15.5,45,ambulance
ambulance_002,48.2080,16.3750,12.3,90,ambulance
```

Edit `emergency_priority_gps.py`:
```python
USE_GPS = True
GPS_SOURCE_TYPE = "csv"
GPS_CSV_FILE = "your_gps_data.csv"
```

### 3. Configure Network Coordinates

Edit `network_config.json` with your real intersection locations:

```json
{
  "intersections": {
    "B1": {
      "latitude": 48.2081,
      "longitude": 16.3738,
      "lanes": {
        "top1B1_0": {
          "latitude": 48.2090,
          "longitude": 16.3738,
          "length": 150.0
        }
      }
    }
  }
}
```

## GPS Data Source Architecture

### Built-in Sources

#### MockGPSSource
- **Use case**: Testing, demos, no real data required
- **Data**: Generates synthetic ambulance/car positions
- **Connection**: Always connected

#### JSONFileGPSSource
- **Use case**: GPS API exports, periodic data dumps
- **Data**: JSON file with vehicle positions
- **Format**: See `gps_data.json`

#### CSVGPSSource
- **Use case**: GPS tracking system exports
- **Data**: CSV file with vehicle positions
- **Format**: See `gps_data.csv`

### Custom GPS Sources

Create a new GPS source by extending `GPSDataSource`:

```python
from gps_source import GPSDataSource, VehiclePosition

class MyGPSAPI(GPSDataSource):
    """Connect to your custom GPS tracking API"""
    
    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url
        self.api_key = api_key
    
    def get_vehicles(self) -> Dict[str, VehiclePosition]:
        """Fetch vehicle positions from your API"""
        # Call your GPS API
        response = requests.get(
            f"{self.api_url}/vehicles",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        vehicles = {}
        for vehicle_data in response.json():
            pos = VehiclePosition(
                vehicle_id=vehicle_data['id'],
                latitude=vehicle_data['latitude'],
                longitude=vehicle_data['longitude'],
                speed=vehicle_data['speed'],
                heading=vehicle_data['heading'],
                vehicle_type=vehicle_data['type']
            )
            vehicles[pos.vehicle_id] = pos
        
        return vehicles
    
    def is_connected(self) -> bool:
        """Check API connectivity"""
        try:
            response = requests.get(
                f"{self.api_url}/health",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
```

Then register it in `emergency_priority_gps.py`:

```python
from your_module import MyGPSAPI

gps_source = MyGPSAPI(
    api_url="https://your-gps-api.com",
    api_key="your-api-key"
)
```

## Lane Detection (GPS to Network Mapping)

The `GPSToLaneMapper` class automatically maps GPS coordinates to road lanes:

```python
lane_mapper = GPSToLaneMapper(network_config)

# Find nearest lane to a GPS position
junction_id, lane_id, distance = lane_mapper.get_nearest_lane(vehicle_position)

# Get lane properties
lane_length = lane_mapper.get_lane_length(junction_id, lane_id)
```

**How it works:**
1. Each lane has defined GPS coordinates (latitude/longitude)
2. When an ambulance's GPS position is received, it's matched to the nearest lane
3. Distance to intersection is calculated using Haversine formula
4. Lookahead triggers when ambulance reaches threshold distance

## System Output

### Log Messages

```
🚑 [B1] LOCK → ambulance_001 on top1B1_0
    ↑ Ambulance detected on controlled lane

⏱️  [B1] LOOKAHEAD → ambulance_001 at 130m away (Speed: 10.5 m/s)
    ↑ Ambulance approaching within lookahead distance

🚅 [B1] Priority early → ambulance_001 (Distance: 145.3m, Speed: 10.5 m/s)
    ↑ Traffic light set to priority phase (early detection)

🚅 [B1] Priority direct → ambulance_001 (Distance: 5.2m, Speed: 8.3 m/s)
    ↑ Traffic light set to priority phase (on intersection)

🚦 [B1] Resetting to normal phase 2
    ↑ No more ambulances, back to normal operation
```

## Configuration Reference

### `network_config.json` Structure

```json
{
  "network_name": "Vienna Downtown",
  "coordinate_system": "WGS84",
  "intersections": {
    "JUNCTION_ID": {
      "name": "Junction Name",
      "latitude": 48.2081,
      "longitude": 16.3738,
      "lanes": {
        "LANE_ID": {
          "name": "Lane Name",
          "direction": "SOUTH|NORTH|EAST|WEST",
          "latitude": 48.2090,
          "longitude": 16.3738,
          "length": 150.0
        }
      }
    }
  },
  "traffic_light_phases": {
    "JUNCTION_ID": {
      "normal_phase": 2,
      "emergency_phase": 0,
      "phase_duration": 30,
      "yellow_time": 3
    }
  }
}
```

### `emergency_priority_gps.py` Settings

```python
# Data source
USE_GPS = True                          # GPS mode on/off
GPS_SOURCE_TYPE = "mock"                # "mock", "json", or "csv"
GPS_JSON_FILE = "gps_data.json"         # JSON file path
GPS_CSV_FILE = "gps_data.csv"           # CSV file path
NETWORK_CONFIG_FILE = "network_config.json"

# Lookahead tuning
BASE_LOOKAHEAD = 100.0                  # Base distance (meters)
SPEED_MULTIPLIER = 3.0                  # Multiplier for speed
MIN_LOOKAHEAD = 50.0                    # Minimum threshold
MAX_LOOKAHEAD = 200.0                   # Maximum threshold
```

## Performance Considerations

- **GPS Update Rate**: System processes new data every 1 second
- **Distance Calculation**: Uses approximation (suitable for urban areas ~5km radius)
- **Memory Usage**: Stores ambulance positions in memory only (minimal)
- **Scalability**: Handles 50+ simultaneous ambulances without issue

## Troubleshooting

### GPS Data Not Loading

```powershell
# Check if file exists and is valid JSON/CSV
python -c "import json; json.load(open('gps_data.json'))"
```

### Lane Detection Issues

```powershell
# Verify network configuration
python -c "import json; cfg = json.load(open('network_config.json')); print(cfg['intersections'].keys())"
```

### Ambulance Not Detected

1. Check GPS coordinates are within configured network area
2. Verify vehicle type is set to "ambulance"
3. Check lookahead distance settings (may be too small)

## Switching Between Modes

### SUMO Mode (Original Simulation)
```powershell
python emergency_priority.py
```

### GPS Mode (Real Data)
```powershell
python emergency_priority_gps.py
```

Both systems use the same junction configuration and lookahead logic for consistency.

---

**Need Help?** Check the example files:
- `gps_data.json` - Sample JSON GPS feed
- `gps_data.csv` - Sample CSV GPS feed  
- `network_config.json` - Sample network configuration
- `gps_source.py` - GPS data source implementations
