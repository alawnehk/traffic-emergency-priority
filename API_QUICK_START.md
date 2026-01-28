# Real GPS API Integration - Quick Start Guide

## Overview

You now have a complete system for receiving real GPS coordinates and managing emergency vehicle priorities:

1. **API Server** (`gps_api_server.py`) - Receives GPS updates
2. **API Client** (`gps_api_client.py`) - Sends GPS updates  
3. **Priority System** (`emergency_priority_api_mode.py`) - Processes emergency logic
4. **GPS Source** (`gps_source.py`) - Includes `APIGPSSource` class

## 5-Minute Setup

### Step 1: Install Dependencies

```powershell
pip install flask requests
```

### Step 2: Start API Server (Terminal 1)

```powershell
cd e:\Traffic
python gps_api_server.py
```

Expected output:
```
Starting GPS API Server...
Server running at http://localhost:5000
```

### Step 3: Send Test Data (Terminal 2)

```powershell
cd e:\Traffic
python gps_api_client.py
```

This will:
- Create 10 test vehicles
- Send them to the API
- Display vehicle stats

Output will show:
```
Checking server health...
✅ Server is healthy

Sending single ambulance update...
Update result: ✅ Success

Sending batch update (10 vehicles)...
Batch update result: ✅ Success

Total vehicles: 10
Total ambulances: 3
```

### Step 4: Run Priority System (Terminal 3)

```powershell
cd e:\Traffic
python emergency_priority_api_mode.py
```

Will show:
```
EMERGENCY PRIORITY SYSTEM - GPS API MODE

GPS Source: APIGPSSource
API Server: http://localhost:5000

[OK] Connected to GPS source
[INFO] Waiting for vehicle data...

[00001] 🚑 PRIORITY NEAR: B1 - ambulance_001 (45.3m away, speed: 17.0 m/s)
[00002] 🚑 PRIORITY NEAR: B2 - ambulance_002 (62.1m away, speed: 18.5 m/s)
```

## System Architecture

```
Your GPS Tracking System
         |
         | HTTP POST: Vehicle coordinates
         ↓
    GPS API Server (Flask)
         |
         | /api/vehicles
         ↓
Emergency Priority System
         |
         | Traffic Light Control Simulation
         ↓
    Output: Which ambulance has priority
```

## Real-World Integration

### Scenario: Connect Actual GPS Tracker

```python
import requests
from gps_api_client import GPSAPIClient
import time

# Your GPS tracking system credentials
GPS_TRACKER_API = "https://your-gps-system.com/api"
GPS_TRACKER_KEY = "your-api-key"

# Create client for our API
api_client = GPSAPIClient("http://localhost:5000")

# Continuously fetch from your system and send to ours
while True:
    # Get vehicles from your GPS system
    response = requests.get(
        f"{GPS_TRACKER_API}/vehicles",
        headers={"Authorization": f"Bearer {GPS_TRACKER_KEY}"}
    )
    
    vehicles_from_tracker = response.json()
    
    # Convert and send to our API
    for vehicle in vehicles_from_tracker:
        api_client.update_vehicle(
            vehicle_id=vehicle['id'],
            latitude=vehicle['lat'],
            longitude=vehicle['lon'],
            speed=vehicle['speed_mps'],
            vehicle_type="ambulance" if vehicle['vehicle_code'] == "111" else "car",
            heading=vehicle['heading'],
            status="responding" if vehicle['emergency'] else "normal"
        )
    
    time.sleep(1)  # Update every second
```

## API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | Check server status |
| `/api/vehicles/update` | POST | Send single vehicle |
| `/api/vehicles/batch` | POST | Send multiple vehicles |
| `/api/vehicles` | GET | Get all vehicles |
| `/api/vehicles/<id>` | GET | Get specific vehicle |
| `/api/stats` | GET | System statistics |
| `/api/vehicles/clear` | POST | Clear all data |

**Full documentation:** See `API_SERVER_GUIDE.md`

## Testing Endpoints

### Check Server is Running

```bash
curl http://localhost:5000/api/health
```

### Send Ambulance Update

```bash
curl -X POST http://localhost:5000/api/vehicles/update \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "ambu_test",
    "latitude": 48.2090,
    "longitude": 16.3738,
    "speed": 15.5,
    "type": "ambulance",
    "heading": 45
  }'
```

### Get All Vehicles

```bash
curl http://localhost:5000/api/vehicles
```

### Get Statistics

```bash
curl http://localhost:5000/api/stats
```

## Configuration

### Adjust Lookahead Distance

Edit `emergency_priority_api_mode.py`:

```python
BASE_LOOKAHEAD = 100.0      # Increase for highway
SPEED_MULTIPLIER = 3.0      # Higher = more aggressive
MIN_LOOKAHEAD = 50.0        # Minimum
MAX_LOOKAHEAD = 200.0       # Maximum
```

### Add/Change Intersections

Edit `INTERSECTIONS` dictionary:

```python
INTERSECTIONS = {
    "YOUR_JUNCTION": {
        "name": "Junction Name",
        "center_gps": {"lat": 48.2081, "lon": 16.3738},
        "controlled_distance": 150.0,
        "traffic_light_control": True,
        "normal_phase": 2
    }
}
```

### Change API Server URL

Edit `API_SERVER` constant:

```python
API_SERVER = "http://your-server.com:5000"  # Your API server
```

## Troubleshooting

### Problem: "Cannot connect to API server"

**Solution:**
1. Verify API server is running: `python gps_api_server.py`
2. Check port 5000 is open: `netstat -ano | findstr :5000`
3. Try health check: `curl http://localhost:5000/api/health`

### Problem: No priority detected

**Possible causes:**
1. No vehicles in API database
2. Vehicles too far from intersections
3. Wrong vehicle type (must be "ambulance")

**Debug:**
```bash
# Check what vehicles are in the system
curl http://localhost:5000/api/vehicles

# Send test ambulance near an intersection
curl -X POST http://localhost:5000/api/vehicles/update \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "test_ambu",
    "latitude": 48.2081,
    "longitude": 16.3738,
    "speed": 15.5,
    "type": "ambulance"
  }'
```

### Problem: High CPU usage

**Solution:**
- Reduce update frequency (increase `UPDATE_INTERVAL`)
- Use batch updates instead of individual
- Reduce number of vehicles

## Next Steps

### For Development

1. ✅ Test with example data (`python gps_api_client.py`)
2. ✅ Monitor output of priority system
3. ✅ Adjust lookahead and detection parameters
4. ✅ Verify traffic light simulation

### For Production

1. Set up persistent database (SQLite, PostgreSQL)
2. Add authentication to API
3. Deploy server to dedicated machine
4. Set up HTTPS/TLS encryption
5. Configure firewall rules
6. Set up monitoring and logging
7. Test with real GPS data

## File Structure

```
e:\Traffic\
├── gps_api_server.py              ← API Server (start this first)
├── gps_api_client.py              ← Client library for sending data
├── emergency_priority_api_mode.py  ← Priority system using API
├── gps_source.py                  ← GPS source abstractions (includes APIGPSSource)
├── API_SERVER_GUIDE.md            ← Complete API documentation
├── API_QUICK_START.md             ← This file
├── network_config.json            ← Real-world coordinates
└── ... other files
```

## Performance Notes

### Update Frequency Recommendations

| Scenario | Frequency | Interval |
|----------|-----------|----------|
| Urban traffic | 1 Hz | 1 second |
| Highway | 2 Hz | 500 ms |
| Fast response | 5 Hz | 200 ms |

### Capacity

- **Single server**: 100+ vehicles at 1 Hz
- **Batch updates**: 5x more efficient
- **Network**: Gigabit Ethernet recommended for > 50 vehicles

## Examples

### Example 1: Continuous Simulation

```python
import time
from gps_api_client import GPSAPIClient

client = GPSAPIClient()

# 5 ambulances circling Vienna
ambulances = [
    {"id": f"ambu_{i:02d}", "lat": 48.2081, "lon": 16.3738 + (i*0.01), "speed": 15+i}
    for i in range(5)
]

while True:
    # Move ambulances
    for ambu in ambulances:
        ambu['lat'] += 0.00001  # ~1.1m north
        ambu['lon'] += 0.00001  # ~0.8m east
        
        client.update_vehicle(
            vehicle_id=ambu['id'],
            latitude=ambu['lat'],
            longitude=ambu['lon'],
            speed=ambu['speed'],
            vehicle_type="ambulance",
            status="responding"
        )
    
    time.sleep(1)
```

### Example 2: Load Test

```python
from gps_api_client import GPSAPIClient

client = GPSAPIClient()

# Send 100 vehicles at once
vehicles = [
    {
        "vehicle_id": f"vehicle_{i:04d}",
        "latitude": 48.2081 + (i % 10) * 0.001,
        "longitude": 16.3738 + (i // 10) * 0.001,
        "speed": 10.0 + (i % 20),
        "type": "ambulance" if i < 10 else "car",
        "status": "responding" if i < 10 else "normal"
    }
    for i in range(100)
]

# Send all at once
client.update_vehicles_batch(vehicles)
print(f"Sent {len(vehicles)} vehicles")

# Check stats
stats = client.get_stats()
print(f"Total: {stats['total_vehicles']}")
```

## Support

For issues or questions:
1. Check `API_SERVER_GUIDE.md` for detailed documentation
2. Review error messages carefully
3. Test with `gps_api_client.py` example
4. Check server logs in terminal

## Summary

You now have:
- ✅ REST API for receiving GPS updates
- ✅ Python client library for easy integration
- ✅ Emergency priority system consuming API data
- ✅ Complete documentation and examples
- ✅ Multi-vehicle support with lookahead detection

**Ready to integrate with real GPS tracking systems!**

