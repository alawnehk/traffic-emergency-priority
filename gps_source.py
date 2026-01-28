#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPS Data Source Module
Provides real-time vehicle position data from GPS feeds
Supports multiple GPS data sources (GPS API, files, live streams)
"""

import json
import csv
from typing import Dict, List, Tuple
from abc import ABC, abstractmethod
from datetime import datetime


class VehiclePosition:
    """Represents a vehicle's current position and properties"""
    
    def __init__(self, vehicle_id: str, latitude: float, longitude: float, 
                 speed: float = 0.0, heading: float = 0.0, vehicle_type: str = "car"):
        self.vehicle_id = vehicle_id
        self.latitude = latitude
        self.longitude = longitude
        self.speed = speed  # meters per second
        self.heading = heading  # degrees (0-360)
        self.vehicle_type = vehicle_type  # "car", "ambulance", "bus", etc.
        self.timestamp = datetime.now()
    
    def distance_to(self, other: 'VehiclePosition') -> float:
        """Calculate distance to another position in meters (approximation)"""
        # Simple Haversine approximation for short distances
        lat_diff = (self.latitude - other.latitude) * 111000  # ~111km per degree
        lon_diff = (self.longitude - other.longitude) * 111000 * \
                   (0.299 * (self.latitude * 3.14159 / 180) ** 0.5)
        return (lat_diff**2 + lon_diff**2) ** 0.5


class GPSDataSource(ABC):
    """Abstract base class for GPS data sources"""
    
    @abstractmethod
    def get_vehicles(self) -> Dict[str, VehiclePosition]:
        """Return dict of {vehicle_id: VehiclePosition}"""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if data source is connected and available"""
        pass


class JSONFileGPSSource(GPSDataSource):
    """Read vehicle positions from JSON file (e.g., GPS API export)"""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.last_read = None
    
    def get_vehicles(self) -> Dict[str, VehiclePosition]:
        """Read vehicles from JSON file
        
        Expected JSON format:
        {
            "timestamp": "2026-01-26T12:34:56Z",
            "vehicles": [
                {
                    "id": "ambulance_001",
                    "lat": 48.2566,
                    "lon": 16.4477,
                    "speed": 15.5,
                    "heading": 45,
                    "type": "ambulance"
                },
                ...
            ]
        }
        """
        vehicles = {}
        try:
            with open(self.filepath, 'r') as f:
                data = json.load(f)
                
            for vehicle_data in data.get('vehicles', []):
                pos = VehiclePosition(
                    vehicle_id=vehicle_data['id'],
                    latitude=vehicle_data['lat'],
                    longitude=vehicle_data['lon'],
                    speed=vehicle_data.get('speed', 0.0),
                    heading=vehicle_data.get('heading', 0.0),
                    vehicle_type=vehicle_data.get('type', 'car')
                )
                vehicles[pos.vehicle_id] = pos
            
            self.last_read = datetime.now()
        except Exception as e:
            print(f"❌ Error reading GPS file: {e}")
        
        return vehicles
    
    def is_connected(self) -> bool:
        """Check if file exists and is readable"""
        try:
            with open(self.filepath, 'r') as f:
                json.load(f)
            return True
        except:
            return False


class CSVGPSSource(GPSDataSource):
    """Read vehicle positions from CSV file (GPS tracking export)"""
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.last_read = None
    
    def get_vehicles(self) -> Dict[str, VehiclePosition]:
        """Read vehicles from CSV file
        
        Expected CSV format:
        vehicle_id,latitude,longitude,speed,heading,type
        ambulance_001,48.2566,16.4477,15.5,45,ambulance
        ambulance_002,48.2580,16.4490,12.3,90,ambulance
        car_001,48.2500,16.4500,8.0,180,car
        """
        vehicles = {}
        try:
            with open(self.filepath, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    pos = VehiclePosition(
                        vehicle_id=row['vehicle_id'],
                        latitude=float(row['latitude']),
                        longitude=float(row['longitude']),
                        speed=float(row.get('speed', 0.0)),
                        heading=float(row.get('heading', 0.0)),
                        vehicle_type=row.get('type', 'car')
                    )
                    vehicles[pos.vehicle_id] = pos
            
            self.last_read = datetime.now()
        except Exception as e:
            print(f"❌ Error reading GPS file: {e}")
        
        return vehicles
    
    def is_connected(self) -> bool:
        """Check if file exists and is readable"""
        try:
            with open(self.filepath, 'r') as f:
                reader = csv.DictReader(f)
                next(reader)  # Try to read one row
            return True
        except:
            return False


class MockGPSSource(GPSDataSource):
    """Mock GPS source for testing without real data"""
    
    def __init__(self):
        # Vienna city center coordinates
        self.base_lat = 48.2081
        self.base_lon = 16.3738
        self.vehicle_counter = 0
    
    def get_vehicles(self) -> Dict[str, VehiclePosition]:
        """Generate mock vehicle positions"""
        vehicles = {}
        
        # Create some mock ambulances
        for i in range(1, 4):
            lat = self.base_lat + (i * 0.001)
            lon = self.base_lon + (i * 0.001)
            pos = VehiclePosition(
                vehicle_id=f"ambulance_{i:03d}",
                latitude=lat,
                longitude=lon,
                speed=15.0 + (i * 2),  # 15, 17, 19 m/s
                heading=(i * 120) % 360,
                vehicle_type="ambulance"
            )
            vehicles[pos.vehicle_id] = pos
        
        # Create some mock cars
        for i in range(1, 11):
            lat = self.base_lat + (i * 0.0005)
            lon = self.base_lon + (i * 0.0005)
            pos = VehiclePosition(
                vehicle_id=f"car_{i:03d}",
                latitude=lat,
                longitude=lon,
                speed=10.0 + (i * 0.5),  # varying speeds
                heading=(i * 36) % 360,
                vehicle_type="car"
            )
            vehicles[pos.vehicle_id] = pos
        
        return vehicles
    
    def is_connected(self) -> bool:
        """Always connected for mock source"""
        return True


class GPSToLaneMapper:
    """Maps GPS coordinates to traffic network lanes"""
    
    def __init__(self, network_config: Dict):
        """
        Initialize with network configuration
        
        network_config format:
        {
            "intersections": {
                "B1": {
                    "latitude": 48.2081,
                    "longitude": 16.3738,
                    "lanes": {
                        "top1B1_0": {"lat": 48.2090, "lon": 16.3738},
                        "A1B1_0": {"lat": 48.2081, "lon": 16.3750}
                    }
                }
            }
        }
        """
        self.network_config = network_config
    
    def get_nearest_lane(self, position: VehiclePosition) -> Tuple[str, str, float]:
        """
        Find nearest lane to GPS position
        
        Returns: (junction_id, lane_id, distance_in_meters)
        """
        nearest_lane = None
        nearest_distance = float('inf')
        nearest_junction = None
        
        for junction_id, junction in self.network_config.get('intersections', {}).items():
            for lane_id, lane_coords in junction.get('lanes', {}).items():
                lane_pos = VehiclePosition(
                    f"lane_{lane_id}",
                    lane_coords.get('lat', lane_coords.get('latitude', 0)),
                    lane_coords.get('lon', lane_coords.get('longitude', 0))
                )
                distance = position.distance_to(lane_pos)
                
                if distance < nearest_distance:
                    nearest_distance = distance
                    nearest_lane = lane_id
                    nearest_junction = junction_id
        
        return nearest_junction, nearest_lane, nearest_distance
    
    def get_lane_length(self, junction_id: str, lane_id: str) -> float:
        """Get lane length in meters"""
        # This would be loaded from network configuration
        return self.network_config.get('intersections', {}).get(junction_id, {}).get('lanes', {}).get(lane_id, {}).get('length', 100.0)


class APIGPSSource(GPSDataSource):
    """Get vehicle positions from GPS API server"""
    
    def __init__(self, api_url: str = "http://localhost:5000"):
        """
        Initialize API GPS source
        
        Args:
            api_url: Base URL of GPS API server
        """
        self.api_url = api_url.rstrip('/')
        self.timeout = 5
        self._connected = False
        self._check_connection()
    
    def _check_connection(self):
        """Check if API server is available"""
        try:
            import requests
            response = requests.get(
                f"{self.api_url}/api/health",
                timeout=self.timeout
            )
            self._connected = response.status_code == 200
        except:
            self._connected = False
    
    def is_connected(self) -> bool:
        """Check if API is available"""
        self._check_connection()
        return self._connected
    
    def get_vehicles(self) -> Dict[str, VehiclePosition]:
        """Get all vehicles from API server"""
        try:
            import requests
            
            if not self._connected:
                self._check_connection()
            
            if not self._connected:
                return {}
            
            response = requests.get(
                f"{self.api_url}/api/vehicles",
                timeout=self.timeout
            )
            
            if response.status_code != 200:
                return {}
            
            data = response.json()
            vehicles = {}
            
            for vehicle_id, vehicle_data in data.get('vehicles', {}).items():
                vehicles[vehicle_id] = VehiclePosition(
                    vehicle_id=vehicle_id,
                    latitude=float(vehicle_data.get('latitude', 0)),
                    longitude=float(vehicle_data.get('longitude', 0)),
                    speed=float(vehicle_data.get('speed', 0)),
                    heading=float(vehicle_data.get('heading', 0)),
                    vehicle_type=vehicle_data.get('type', 'car')
                )
            
            return vehicles
        
        except ImportError:
            print("Warning: requests library not installed. Run: pip install requests")
            return {}
        except Exception as e:
            print(f"Error getting vehicles from API: {e}")
            return {}


# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("GPS Data Source Module - Testing")
    print("=" * 60)
    
    # Test mock GPS source
    print("\n[Mock GPS Source]")
    mock_source = MockGPSSource()
    if mock_source.is_connected():
        vehicles = mock_source.get_vehicles()
        print(f"Connected! Found {len(vehicles)} vehicles")
        for vid, pos in list(vehicles.items())[:3]:
            print(f"  {vid}: ({pos.latitude:.4f}, {pos.longitude:.4f}), Speed: {pos.speed:.1f} m/s")
    else:
        print("Not connected!")
    
    # Test JSON file source
    print("\n[JSON File GPS Source]")
    json_source = JSONFileGPSSource("gps_data.json")
    if json_source.is_connected():
        print("GPS data file found and ready!")
    else:
        print("GPS data file not found (expected)")
    
    # Test CSV file source
    print("\n[CSV File GPS Source]")
    csv_source = CSVGPSSource("gps_data.csv")
    if csv_source.is_connected():
        print("GPS data file found and ready!")
    else:
        print("GPS data file not found (expected)")
    
    # Test API source
    print("\n[API GPS Source]")
    api_source = APIGPSSource("http://localhost:5000")
    if api_source.is_connected():
        vehicles = api_source.get_vehicles()
        if vehicles:
            print(f"Connected to API! Found {len(vehicles)} vehicles")
            for vid, pos in list(vehicles.items())[:3]:
                print(f"  {vid}: ({pos.latitude:.4f}, {pos.longitude:.4f})")
        else:
            print("Connected to API but no vehicles yet")
    else:
        print("API not available (make sure server is running)")
    
    print("\n" + "=" * 60)
