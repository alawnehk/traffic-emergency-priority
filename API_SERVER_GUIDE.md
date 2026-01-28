# GPS API Server - Complete Guide

## Overview

The GPS API Server is a REST API that receives real GPS coordinates from external sources (GPS tracking systems, mobile apps, simulators) and serves them to the emergency priority system.

This allows:
- ✅ Real-time vehicle position updates from any GPS source
- ✅ Multiple simultaneous ambulances and vehicles
- ✅ Integration with existing GPS tracking systems
- ✅ Testing without SUMO simulation

## Architecture

```
External GPS Source (Tracking System, Mobile App, etc.)
                    |
                    | HTTP POST with vehicle coordinates
                    ↓
            GPS API Server (Flask)
                    |
            In-Memory Vehicle Storage
                    |
                    | HTTP GET vehicles
                    ↓
    Emergency Priority System (GPS-based or Hybrid)
                    |
            Traffic Light Control
```

## Installation

### 1. Install Flask (if not already installed)

```powershell
pip install flask requests
```

### 2. Start the API Server

```powershell
python gps_api_server.py
```

Expected output:
```
Starting GPS API Server...
Server running at http://localhost:5000

Endpoints:
  GET  /api/health              - Health check
  POST /api/vehicles/update     - Update single vehicle
  POST /api/vehicles/batch      - Update multiple vehicles
  GET  /api/vehicles            - Get all vehicles
  GET  /api/vehicles/<id>       - Get specific vehicle
  DELETE /api/vehicles/<id>     - Remove vehicle
  POST /api/vehicles/clear      - Clear all vehicles
  GET  /api/stats               - System statistics
```

## API Endpoints

### 1. Health Check

**Request:**
```
GET http://localhost:5000/api/health
```

**Response (200):**
```json
{
    "status": "healthy",
    "timestamp": "2026-01-26T12:34:56Z",
    "vehicles_tracked": 5
}
```

Use this to verify the server is running before sending vehicle data.

### 2. Update Single Vehicle

**Request:**
```
POST http://localhost:5000/api/vehicles/update
Content-Type: application/json

{
    "vehicle_id": "ambulance_001",
    "latitude": 48.2090,
    "longitude": 16.3738,
    "speed": 15.5,
    "heading": 45.0,
    "type": "ambulance",
    "status": "responding",
    "timestamp": "2026-01-26T12:34:56Z"
}
```

**Parameters:**

| Field | Type | Required | Range | Description |
|-------|------|----------|-------|-------------|
| vehicle_id | string | Yes | - | Unique vehicle identifier |
| latitude | float | Yes | -90 to 90 | GPS latitude |
| longitude | float | Yes | -180 to 180 | GPS longitude |
| speed | float | Yes | >= 0 | Speed in meters/second |
| heading | float | No | 0-360 | Direction in degrees |
| type | string | Yes | ambulance, car, truck, bus, motorcycle | Vehicle type |
| status | string | No | - | Vehicle status (responding, idle, etc.) |
| timestamp | string | No | ISO 8601 | Event timestamp (server adds if omitted) |

**Response (200):**
```json
{
    "success": true,
    "message": "Vehicle ambulance_001 updated",
    "vehicle_id": "ambulance_001"
}
```

**Example with Python requests:**

```python
import requests

api_url = "http://localhost:5000"

data = {
    "vehicle_id": "ambulance_001",
    "latitude": 48.2090,
    "longitude": 16.3738,
    "speed": 15.5,
    "type": "ambulance",
    "heading": 45.0,
    "status": "responding"
}

response = requests.post(
    f"{api_url}/api/vehicles/update",
    json=data
)

print(response.json())
```

### 3. Update Multiple Vehicles (Batch)

**Request:**
```
POST http://localhost:5000/api/vehicles/batch
Content-Type: application/json

{
    "timestamp": "2026-01-26T12:34:56Z",
    "vehicles": [
        {
            "vehicle_id": "ambulance_001",
            "latitude": 48.2090,
            "longitude": 16.3738,
            "speed": 15.5,
            "type": "ambulance",
            "status": "responding"
        },
        {
            "vehicle_id": "car_001",
            "latitude": 48.2085,
            "longitude": 16.3740,
            "speed": 10.0,
            "type": "car"
        }
    ]
}
```

**Response (200):**
```json
{
    "success": true,
    "updated_vehicles": 2,
    "total_vehicles": 2,
    "errors": null
}
```

**Advantages:**
- More efficient than single updates
- Atomic timestamp for all vehicles
- Better for high-frequency GPS feeds

### 4. Get All Vehicles

**Request:**
```
GET http://localhost:5000/api/vehicles
GET http://localhost:5000/api/vehicles?type=ambulance
GET http://localhost:5000/api/vehicles?status=responding
```

**Response (200):**
```json
{
    "count": 5,
    "vehicles": {
        "ambulance_001": {
            "latitude": 48.2090,
            "longitude": 16.3738,
            "speed": 15.5,
            "heading": 45.0,
            "type": "ambulance",
            "status": "responding",
            "timestamp": "2026-01-26T12:34:56Z",
            "last_updated": "2026-01-26T12:34:57Z"
        },
        ...
    },
    "timestamp": "2026-01-26T12:34:57Z"
}
```

### 5. Get Single Vehicle

**Request:**
```
GET http://localhost:5000/api/vehicles/ambulance_001
```

**Response (200):**
```json
{
    "vehicle_id": "ambulance_001",
    "data": {
        "latitude": 48.2090,
        "longitude": 16.3738,
        "speed": 15.5,
        "heading": 45.0,
        "type": "ambulance",
        "status": "responding",
        "timestamp": "2026-01-26T12:34:56Z",
        "last_updated": "2026-01-26T12:34:57Z"
    },
    "timestamp": "2026-01-26T12:34:57Z"
}
```

### 6. Delete Vehicle

**Request:**
```
DELETE http://localhost:5000/api/vehicles/ambulance_001
```

**Response (200):**
```json
{
    "success": true,
    "message": "Vehicle ambulance_001 removed"
}
```

### 7. Clear All Vehicles

**Request:**
```
POST http://localhost:5000/api/vehicles/clear
```

**Response (200):**
```json
{
    "success": true,
    "message": "Cleared 5 vehicles"
}
```

### 8. Get Statistics

**Request:**
```
GET http://localhost:5000/api/stats
```

**Response (200):**
```json
{
    "total_vehicles": 5,
    "ambulances": 2,
    "cars": 3,
    "other": 0,
    "average_speed": 12.5,
    "statuses": {
        "responding": 2,
        "normal": 3
    },
    "timestamp": "2026-01-26T12:34:57Z"
}
```

Great for monitoring system load and vehicle distribution.

## Using the Python Client Library

The `gps_api_client.py` provides a simple Python library for interacting with the API:

```python
from gps_api_client import GPSAPIClient

# Create client
client = GPSAPIClient("http://localhost:5000")

# Check health
if not client.health_check():
    print("Server not running!")
    exit(1)

# Update single vehicle
client.update_vehicle(
    vehicle_id="ambulance_001",
    latitude=48.2090,
    longitude=16.3738,
    speed=15.5,
    vehicle_type="ambulance",
    heading=45.0,
    status="responding"
)

# Get all ambulances
ambulances = client.get_vehicles(vehicle_type="ambulance")
print(f"Active ambulances: {ambulances['count']}")

# Get stats
stats = client.get_stats()
print(f"Average speed: {stats['average_speed']} m/s")
```

## Integration Examples

### Example 1: Simulate GPS Tracking System

```python
import time
from gps_api_client import GPSAPIClient

client = GPSAPIClient()

# Simulate 3 ambulances moving across Vienna
ambulances = [
    {"id": "ambu_01", "lat": 48.2050, "lon": 16.3700, "speed": 18.0},
    {"id": "ambu_02", "lat": 48.2100, "lon": 16.3750, "speed": 20.0},
    {"id": "ambu_03", "lat": 48.2080, "lon": 16.3720, "speed": 15.5},
]

while True:
    for ambu in ambulances:
        # Simulate movement
        ambu['lat'] += 0.0001
        ambu['lon'] += 0.0002
        
        # Send to API
        client.update_vehicle(
            vehicle_id=ambu['id'],
            latitude=ambu['lat'],
            longitude=ambu['lon'],
            speed=ambu['speed'],
            vehicle_type="ambulance",
            status="responding"
        )
    
    time.sleep(1)  # Update every second
```

### Example 2: Connect Emergency Priority System to API

```python
from gps_api_client import GPSAPIClient
from gps_source import APIGPSSource
from emergency_priority_gps import run_priority_system

# Create API-based GPS source
api_source = APIGPSSource("http://localhost:5000")

# Run emergency priority with API data
run_priority_system(gps_source=api_source)
```

### Example 3: Integration with Real GPS Tracking

```python
# Connect to your real GPS tracking API
# Example: Samsara, Geotab, Verizon Fleet, etc.

from gps_api_client import GPSAPIClient

client = GPSAPIClient()

def get_real_gps_data():
    """Get data from your GPS tracking system"""
    # Example: call Samsara API
    # response = requests.get("https://api.samsara.com/v1/fleet/vehicles")
    # return response.json()
    pass

while True:
    # Get from real GPS system
    real_vehicles = get_real_gps_data()
    
    # Convert to our format and send
    for vehicle in real_vehicles:
        client.update_vehicle(
            vehicle_id=vehicle['id'],
            latitude=vehicle['latitude'],
            longitude=vehicle['longitude'],
            speed=vehicle['speed_mps'],
            vehicle_type=vehicle['type'],
            heading=vehicle['heading'],
            status=vehicle['status']
        )
    
    time.sleep(1)  # Update frequency based on your GPS system
```

## Testing the API

### Test 1: Basic Health Check

```bash
curl http://localhost:5000/api/health
```

### Test 2: Send Single Vehicle

```bash
curl -X POST http://localhost:5000/api/vehicles/update \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "test_ambulance",
    "latitude": 48.2090,
    "longitude": 16.3738,
    "speed": 15.5,
    "type": "ambulance",
    "status": "responding"
  }'
```

### Test 3: Get All Vehicles

```bash
curl http://localhost:5000/api/vehicles
```

### Test 4: Run Example Client

```powershell
python gps_api_client.py
```

This runs the included example which:
1. Checks server health
2. Clears previous data
3. Sends 10 test vehicles
4. Retrieves and displays them
5. Gets system statistics

## Performance Considerations

### Update Frequency

Recommended frequencies depend on ambulance speed:

| Speed Range | Frequency | Interval |
|-------------|-----------|----------|
| 0-30 km/h (city) | 1 Hz | 1 second |
| 30-60 km/h (suburban) | 2 Hz | 500 ms |
| 60-120 km/h (highway) | 5 Hz | 200 ms |
| 120+ km/h (fast) | 10 Hz | 100 ms |

### Server Capacity

The API can handle:
- **Typical scenario**: 50+ vehicles with 1 Hz update rate
- **High load**: 100+ vehicles with local caching
- **Optimization**: Use batch endpoint for multiple vehicles

For higher capacity, consider:
- Using batch updates instead of individual
- Implementing client-side buffering
- Adding Redis caching layer (future enhancement)

## Troubleshooting

### Error: Connection Refused

**Problem:** "Cannot connect to API server"

**Solution:**
1. Verify server is running: `python gps_api_server.py`
2. Check port 5000 is not blocked
3. Verify URL: `http://localhost:5000` (or your server IP)

### Error: Invalid Data

**Problem:** "Missing required fields" or "Invalid latitude"

**Solution:**
- Check all required fields are present
- Verify data types (latitude/longitude are floats)
- Verify ranges (lat: -90 to 90, lon: -180 to 180)

### Error: Server Crashed

**Problem:** Flask server exits unexpectedly

**Solution:**
1. Check error message in terminal
2. Verify JSON is valid: `json.dumps(data)` before sending
3. Check port 5000 is not in use: `netstat -ano | findstr :5000`
4. Restart server: `python gps_api_server.py`

### High Latency

**Problem:** API responses are slow

**Solution:**
1. Use batch endpoint for multiple vehicles
2. Reduce update frequency if not needed
3. Check network connectivity
4. Consider server location (same machine faster than network)

## Security Notes

**Current Implementation (Development):**
- ✅ Input validation on coordinates and types
- ⚠️ No authentication (suitable for local network)
- ⚠️ No rate limiting

**For Production Deployment:**
- Add API key authentication
- Implement rate limiting
- Use HTTPS/TLS encryption
- Add request logging
- Deploy behind reverse proxy (nginx)
- Consider containerization (Docker)

## Next Steps

1. ✅ Start API server: `python gps_api_server.py`
2. ✅ Test with client: `python gps_api_client.py`
3. ✅ Create APIGPSSource in priority system
4. ✅ Connect your real GPS tracking system
5. ✅ Run emergency priority with API data
6. ✅ Monitor stats: `GET /api/stats`

## Advanced: Custom Extensions

### Add Authentication

```python
from functools import wraps
from flask import request

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token or not token.startswith('Bearer '):
            return {"error": "Missing API key"}, 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/vehicles/update', methods=['POST'])
@require_api_key
def update_vehicle():
    # ... existing code ...
```

### Add Database Persistence

```python
# Instead of in-memory dict, use SQLAlchemy
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vehicles.db'
db = SQLAlchemy(app)

class Vehicle(db.Model):
    vehicle_id = db.Column(db.String(50), primary_key=True)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    # ... etc
```

### Add WebSocket for Real-Time Updates

```python
from flask_socketio import SocketIO, emit

socketio = SocketIO(app)

@socketio.on('subscribe_vehicles')
def handle_subscribe():
    emit('vehicle_update', vehicles_data)
```

