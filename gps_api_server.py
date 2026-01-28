"""
Real-Time GPS API Server

Receives real GPS coordinates from vehicles and stores them for consumption
by the emergency priority system.

Features:
- REST API to receive vehicle GPS updates
- In-memory vehicle tracking
- Health check endpoint
- Real-time vehicle list endpoint
"""

from flask import Flask, request, jsonify
from datetime import datetime
from typing import Dict, List
import threading
import json

app = Flask(__name__)

# Thread-safe vehicle data storage
vehicles_lock = threading.Lock()
vehicles_data: Dict[str, Dict] = {}

# =============================
# Vehicle Data Structure
# =============================
# vehicles_data = {
#     "ambulance_001": {
#         "latitude": 48.2090,
#         "longitude": 16.3738,
#         "speed": 15.5,
#         "heading": 45.0,
#         "type": "ambulance",
#         "timestamp": "2026-01-26T12:34:56Z",
#         "status": "responding",
#         "last_updated": "2026-01-26T12:34:56Z"
#     },
#     ...
# }

# =============================
# Configuration
# =============================

# Maximum age of vehicle data before it's considered stale (seconds)
VEHICLE_STALE_TIMEOUT = 30

# =============================
# Routes
# =============================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "vehicles_tracked": len(vehicles_data)
    }), 200


@app.route('/api/vehicles/update', methods=['POST'])
def update_vehicle():
    """
    Update a single vehicle position
    
    POST /api/vehicles/update
    Content-Type: application/json
    
    {
        "vehicle_id": "ambulance_001",
        "latitude": 48.2090,
        "longitude": 16.3738,
        "speed": 15.5,
        "heading": 45.0,
        "type": "ambulance",
        "status": "responding"
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['vehicle_id', 'latitude', 'longitude', 'speed', 'type']
        missing = [f for f in required_fields if f not in data]
        
        if missing:
            return jsonify({
                "error": "Missing required fields",
                "missing_fields": missing
            }), 400
        
        # Validate data types and ranges
        vehicle_id = str(data['vehicle_id'])
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        speed = float(data['speed'])
        heading = float(data.get('heading', 0.0))
        vehicle_type = str(data['type']).lower()
        status = str(data.get('status', 'normal'))
        
        # Validate ranges
        if not (-90 <= latitude <= 90):
            return jsonify({"error": "Invalid latitude (must be -90 to 90)"}), 400
        if not (-180 <= longitude <= 180):
            return jsonify({"error": "Invalid longitude (must be -180 to 180)"}), 400
        if speed < 0:
            return jsonify({"error": "Speed cannot be negative"}), 400
        if not (0 <= heading < 360):
            return jsonify({"error": "Heading must be 0-360 degrees"}), 400
        if vehicle_type not in ['ambulance', 'car', 'truck', 'bus', 'motorcycle']:
            return jsonify({"error": "Invalid vehicle type"}), 400
        
        # Update vehicle in thread-safe manner
        with vehicles_lock:
            vehicles_data[vehicle_id] = {
                "latitude": latitude,
                "longitude": longitude,
                "speed": speed,
                "heading": heading,
                "type": vehicle_type,
                "status": status,
                "timestamp": data.get('timestamp', datetime.utcnow().isoformat() + "Z"),
                "last_updated": datetime.utcnow().isoformat() + "Z"
            }
        
        return jsonify({
            "success": True,
            "message": f"Vehicle {vehicle_id} updated",
            "vehicle_id": vehicle_id
        }), 200
    
    except ValueError as e:
        return jsonify({"error": f"Invalid data type: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/vehicles/batch', methods=['POST'])
def update_vehicles_batch():
    """
    Update multiple vehicles at once
    
    POST /api/vehicles/batch
    Content-Type: application/json
    
    {
        "timestamp": "2026-01-26T12:34:56Z",
        "vehicles": [
            {
                "vehicle_id": "ambulance_001",
                "latitude": 48.2090,
                "longitude": 16.3738,
                "speed": 15.5,
                "heading": 45.0,
                "type": "ambulance",
                "status": "responding"
            },
            {
                "vehicle_id": "car_001",
                "latitude": 48.2085,
                "longitude": 16.3740,
                "speed": 10.0,
                "heading": 90.0,
                "type": "car",
                "status": "normal"
            }
        ]
    }
    """
    try:
        data = request.get_json()
        
        if 'vehicles' not in data:
            return jsonify({"error": "Missing 'vehicles' array"}), 400
        
        vehicles_list = data['vehicles']
        if not isinstance(vehicles_list, list):
            return jsonify({"error": "'vehicles' must be an array"}), 400
        
        updated_count = 0
        errors = []
        
        batch_timestamp = data.get('timestamp', datetime.utcnow().isoformat() + "Z")
        
        with vehicles_lock:
            for idx, vehicle in enumerate(vehicles_list):
                try:
                    # Same validation as single update
                    required_fields = ['vehicle_id', 'latitude', 'longitude', 'speed', 'type']
                    if not all(f in vehicle for f in required_fields):
                        errors.append(f"Vehicle {idx}: missing required fields")
                        continue
                    
                    vehicle_id = str(vehicle['vehicle_id'])
                    latitude = float(vehicle['latitude'])
                    longitude = float(vehicle['longitude'])
                    speed = float(vehicle['speed'])
                    heading = float(vehicle.get('heading', 0.0))
                    vehicle_type = str(vehicle['type']).lower()
                    status = str(vehicle.get('status', 'normal'))
                    
                    if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
                        errors.append(f"Vehicle {idx}: invalid coordinates")
                        continue
                    
                    if speed < 0 or not (0 <= heading < 360):
                        errors.append(f"Vehicle {idx}: invalid speed/heading")
                        continue
                    
                    vehicles_data[vehicle_id] = {
                        "latitude": latitude,
                        "longitude": longitude,
                        "speed": speed,
                        "heading": heading,
                        "type": vehicle_type,
                        "status": status,
                        "timestamp": vehicle.get('timestamp', batch_timestamp),
                        "last_updated": datetime.utcnow().isoformat() + "Z"
                    }
                    updated_count += 1
                
                except Exception as e:
                    errors.append(f"Vehicle {idx}: {str(e)}")
        
        return jsonify({
            "success": True,
            "updated_vehicles": updated_count,
            "total_vehicles": len(vehicles_list),
            "errors": errors if errors else None
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """
    Get all vehicles
    
    GET /api/vehicles
    GET /api/vehicles?type=ambulance
    GET /api/vehicles?status=responding
    """
    vehicle_type = request.args.get('type', None)
    status = request.args.get('status', None)
    
    with vehicles_lock:
        filtered = vehicles_data.copy()
        
        if vehicle_type:
            filtered = {k: v for k, v in filtered.items() 
                       if v['type'].lower() == vehicle_type.lower()}
        
        if status:
            filtered = {k: v for k, v in filtered.items() 
                       if v['status'].lower() == status.lower()}
    
    return jsonify({
        "count": len(filtered),
        "vehicles": filtered,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }), 200


@app.route('/api/vehicles/<vehicle_id>', methods=['GET'])
def get_vehicle(vehicle_id):
    """Get single vehicle by ID"""
    with vehicles_lock:
        if vehicle_id not in vehicles_data:
            return jsonify({"error": f"Vehicle {vehicle_id} not found"}), 404
        
        return jsonify({
            "vehicle_id": vehicle_id,
            "data": vehicles_data[vehicle_id],
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }), 200


@app.route('/api/vehicles/<vehicle_id>', methods=['DELETE'])
def delete_vehicle(vehicle_id):
    """Delete vehicle from tracking"""
    with vehicles_lock:
        if vehicle_id not in vehicles_data:
            return jsonify({"error": f"Vehicle {vehicle_id} not found"}), 404
        
        del vehicles_data[vehicle_id]
    
    return jsonify({
        "success": True,
        "message": f"Vehicle {vehicle_id} removed"
    }), 200


@app.route('/api/vehicles/clear', methods=['POST'])
def clear_all_vehicles():
    """Clear all vehicle data"""
    with vehicles_lock:
        count = len(vehicles_data)
        vehicles_data.clear()
    
    return jsonify({
        "success": True,
        "message": f"Cleared {count} vehicles"
    }), 200


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    with vehicles_lock:
        total = len(vehicles_data)
        ambulances = sum(1 for v in vehicles_data.values() if v['type'] == 'ambulance')
        cars = sum(1 for v in vehicles_data.values() if v['type'] == 'car')
        avg_speed = sum(v['speed'] for v in vehicles_data.values()) / total if total > 0 else 0
        
        statuses = {}
        for v in vehicles_data.values():
            status = v['status']
            statuses[status] = statuses.get(status, 0) + 1
    
    return jsonify({
        "total_vehicles": total,
        "ambulances": ambulances,
        "cars": cars,
        "other": total - ambulances - cars,
        "average_speed": round(avg_speed, 2),
        "statuses": statuses,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }), 200


# =============================
# Error Handlers
# =============================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500


# =============================
# Entry Point
# =============================

if __name__ == '__main__':
    print("Starting GPS API Server...")
    print("Server running at http://localhost:5000")
    print("\nEndpoints:")
    print("  GET  /api/health              - Health check")
    print("  POST /api/vehicles/update     - Update single vehicle")
    print("  POST /api/vehicles/batch      - Update multiple vehicles")
    print("  GET  /api/vehicles            - Get all vehicles")
    print("  GET  /api/vehicles/<id>       - Get specific vehicle")
    print("  DELETE /api/vehicles/<id>     - Remove vehicle")
    print("  POST /api/vehicles/clear      - Clear all vehicles")
    print("  GET  /api/stats               - System statistics")
    print("\nDocumentation: See gps_api_server.py or API_SERVER_GUIDE.md")
    
    # Run server (set debug=False for production)
    app.run(host='0.0.0.0', port=5000, debug=False)
