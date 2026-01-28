"""
GPS API Client Library

Simple client for sending vehicle GPS data to the API server.
Can be used by external GPS tracking systems, mobile apps, or simulators.
"""

import requests
import json
from typing import Dict, List, Optional
from datetime import datetime

class GPSAPIClient:
    """Client for communicating with GPS API server"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of GPS API server (default: localhost:5000)
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = 10  # seconds
    
    def health_check(self) -> bool:
        """
        Check if server is healthy
        
        Returns:
            True if server is responding, False otherwise
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/health",
                timeout=self.timeout
            )
            return response.status_code == 200
        except:
            return False
    
    def update_vehicle(self,
                      vehicle_id: str,
                      latitude: float,
                      longitude: float,
                      speed: float,
                      vehicle_type: str = "car",
                      heading: float = 0.0,
                      status: str = "normal",
                      timestamp: Optional[str] = None) -> bool:
        """
        Update single vehicle position
        
        Args:
            vehicle_id: Unique vehicle identifier
            latitude: GPS latitude (-90 to 90)
            longitude: GPS longitude (-180 to 180)
            speed: Speed in m/s
            vehicle_type: Type of vehicle (ambulance, car, truck, bus, motorcycle)
            heading: Direction in degrees (0-360)
            status: Vehicle status (normal, responding, idle, etc.)
            timestamp: ISO timestamp (optional, server will add if not provided)
        
        Returns:
            True if successful, False otherwise
        """
        data = {
            "vehicle_id": vehicle_id,
            "latitude": latitude,
            "longitude": longitude,
            "speed": speed,
            "type": vehicle_type,
            "heading": heading,
            "status": status
        }
        
        if timestamp:
            data["timestamp"] = timestamp
        
        try:
            response = requests.post(
                f"{self.base_url}/api/vehicles/update",
                json=data,
                timeout=self.timeout
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error updating vehicle: {e}")
            return False
    
    def update_vehicles_batch(self,
                             vehicles: List[Dict],
                             timestamp: Optional[str] = None) -> bool:
        """
        Update multiple vehicles at once
        
        Args:
            vehicles: List of vehicle dictionaries with keys:
                     vehicle_id, latitude, longitude, speed, type,
                     [heading], [status], [timestamp]
            timestamp: Batch timestamp (optional)
        
        Returns:
            True if successful, False otherwise
        
        Example:
            vehicles = [
                {
                    "vehicle_id": "ambulance_001",
                    "latitude": 48.2090,
                    "longitude": 16.3738,
                    "speed": 15.5,
                    "type": "ambulance",
                    "heading": 45,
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
            client.update_vehicles_batch(vehicles)
        """
        data = {"vehicles": vehicles}
        
        if timestamp:
            data["timestamp"] = timestamp
        else:
            data["timestamp"] = datetime.utcnow().isoformat() + "Z"
        
        try:
            response = requests.post(
                f"{self.base_url}/api/vehicles/batch",
                json=data,
                timeout=self.timeout
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error updating vehicles batch: {e}")
            return False
    
    def get_vehicles(self,
                    vehicle_type: Optional[str] = None,
                    status: Optional[str] = None) -> Dict:
        """
        Get all vehicles (or filtered)
        
        Args:
            vehicle_type: Filter by type (ambulance, car, etc.)
            status: Filter by status (responding, idle, etc.)
        
        Returns:
            Dictionary with vehicles data or empty dict on error
        """
        try:
            params = {}
            if vehicle_type:
                params['type'] = vehicle_type
            if status:
                params['status'] = status
            
            response = requests.get(
                f"{self.base_url}/api/vehicles",
                params=params,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Error getting vehicles: {e}")
            return {}
    
    def get_vehicle(self, vehicle_id: str) -> Dict:
        """
        Get single vehicle data
        
        Args:
            vehicle_id: Vehicle identifier
        
        Returns:
            Vehicle data dictionary or empty dict if not found
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/vehicles/{vehicle_id}",
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Error getting vehicle: {e}")
            return {}
    
    def delete_vehicle(self, vehicle_id: str) -> bool:
        """
        Delete vehicle from tracking
        
        Args:
            vehicle_id: Vehicle identifier
        
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.delete(
                f"{self.base_url}/api/vehicles/{vehicle_id}",
                timeout=self.timeout
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error deleting vehicle: {e}")
            return False
    
    def clear_all(self) -> bool:
        """
        Clear all vehicles from server
        
        Returns:
            True if successful, False otherwise
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/vehicles/clear",
                timeout=self.timeout
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error clearing vehicles: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """
        Get system statistics
        
        Returns:
            Statistics dictionary (total, ambulances, cars, etc.)
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/stats",
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {}


# =============================
# Example Usage
# =============================

if __name__ == "__main__":
    # Create client
    client = GPSAPIClient("http://localhost:5000")
    
    # Check health
    print("Checking server health...")
    if client.health_check():
        print("✅ Server is healthy")
    else:
        print("❌ Server is not responding")
        exit(1)
    
    # Clear previous data
    print("\nClearing previous vehicle data...")
    client.clear_all()
    
    # Send single vehicle
    print("\nSending single ambulance update...")
    success = client.update_vehicle(
        vehicle_id="ambulance_001",
        latitude=48.2090,
        longitude=16.3738,
        speed=15.5,
        vehicle_type="ambulance",
        heading=45.0,
        status="responding"
    )
    print(f"Update result: {'✅ Success' if success else '❌ Failed'}")
    
    # Send batch update
    print("\nSending batch update (10 vehicles)...")
    vehicles = [
        {
            "vehicle_id": f"ambulance_{i:03d}",
            "latitude": 48.2080 + (i * 0.0001),
            "longitude": 16.3738 + (i * 0.0001),
            "speed": 15.0 + (i * 0.5),
            "type": "ambulance",
            "heading": (i * 36) % 360,
            "status": "responding"
        } if i < 3 else {
            "vehicle_id": f"car_{i:03d}",
            "latitude": 48.2075 + (i * 0.0001),
            "longitude": 16.3740 + (i * 0.0001),
            "speed": 10.0 + (i * 0.3),
            "type": "car",
            "status": "normal"
        }
        for i in range(10)
    ]
    
    success = client.update_vehicles_batch(vehicles)
    print(f"Batch update result: {'✅ Success' if success else '❌ Failed'}")
    
    # Get all vehicles
    print("\nGetting all vehicles...")
    all_vehicles = client.get_vehicles()
    print(f"Total vehicles: {all_vehicles.get('count', 0)}")
    
    # Get ambulances only
    print("\nGetting ambulances only...")
    ambulances = client.get_vehicles(vehicle_type="ambulance")
    print(f"Total ambulances: {ambulances.get('count', 0)}")
    
    # Get single vehicle
    print("\nGetting ambulance_001...")
    vehicle = client.get_vehicle("ambulance_001")
    if vehicle:
        print(f"Position: {vehicle.get('data', {}).get('latitude')}, "
              f"{vehicle.get('data', {}).get('longitude')}")
    
    # Get statistics
    print("\nGetting server statistics...")
    stats = client.get_stats()
    print(f"Total: {stats.get('total_vehicles', 0)}")
    print(f"Ambulances: {stats.get('ambulances', 0)}")
    print(f"Cars: {stats.get('cars', 0)}")
    print(f"Average Speed: {stats.get('average_speed', 0)} m/s")
    print(f"Statuses: {stats.get('statuses', {})}")
