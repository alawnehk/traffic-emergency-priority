"""
Integration Test - GPS API System

Verifies that API server, client, and priority system work together.
Run this after starting the API server to test full integration.
"""

import requests
import json
import time
from gps_api_client import GPSAPIClient
from gps_source import APIGPSSource

def test_api_health():
    """Test 1: API server is responding"""
    print("\n[TEST 1] API Server Health Check")
    print("-" * 50)
    
    try:
        response = requests.get("http://localhost:5000/api/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Server is healthy")
            print(f"   Status: {data['status']}")
            print(f"   Vehicles tracked: {data['vehicles_tracked']}")
            return True
        else:
            print(f"❌ Server returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print(f"   Make sure API server is running: python gps_api_server.py")
        return False

def test_client_basic():
    """Test 2: API client operations"""
    print("\n[TEST 2] API Client Basic Operations")
    print("-" * 50)
    
    client = GPSAPIClient("http://localhost:5000")
    
    # Clear previous data
    print("Clearing previous data...")
    client.clear_all()
    time.sleep(0.5)
    
    # Test single vehicle update
    print("Sending single vehicle...")
    success = client.update_vehicle(
        vehicle_id="test_ambulance_001",
        latitude=48.2090,
        longitude=16.3738,
        speed=15.5,
        vehicle_type="ambulance",
        heading=45.0,
        status="responding"
    )
    
    if success:
        print("✅ Single vehicle update successful")
    else:
        print("❌ Single vehicle update failed")
        return False
    
    # Test batch update
    print("Sending batch update (10 vehicles)...")
    vehicles = [
        {
            "vehicle_id": f"vehicle_{i:03d}",
            "latitude": 48.2081 + (i * 0.0001),
            "longitude": 16.3738 + (i * 0.0001),
            "speed": 10.0 + (i * 0.5),
            "type": "ambulance" if i < 3 else "car",
            "status": "responding" if i < 3 else "normal"
        }
        for i in range(10)
    ]
    
    success = client.update_vehicles_batch(vehicles)
    if success:
        print("✅ Batch update successful")
    else:
        print("❌ Batch update failed")
        return False
    
    return True

def test_get_vehicles():
    """Test 3: Retrieve vehicle data"""
    print("\n[TEST 3] Retrieve Vehicle Data")
    print("-" * 50)
    
    client = GPSAPIClient("http://localhost:5000")
    
    # Get all vehicles
    print("Getting all vehicles...")
    all_vehicles = client.get_vehicles()
    count = all_vehicles.get('count', 0)
    
    if count > 0:
        print(f"✅ Retrieved {count} vehicles")
    else:
        print(f"❌ No vehicles found (expected at least 1)")
        return False
    
    # Get ambulances only
    print("Getting ambulances only...")
    ambulances = client.get_vehicles(vehicle_type="ambulance")
    ambu_count = ambulances.get('count', 0)
    
    if ambu_count > 0:
        print(f"✅ Retrieved {ambu_count} ambulances")
    else:
        print(f"❌ No ambulances found")
        return False
    
    # Get single vehicle
    print("Getting single vehicle...")
    vehicle = client.get_vehicle("test_ambulance_001")
    
    if vehicle and 'data' in vehicle:
        lat = vehicle['data']['latitude']
        lon = vehicle['data']['longitude']
        print(f"✅ Retrieved vehicle at ({lat:.4f}, {lon:.4f})")
    else:
        print(f"❌ Could not retrieve vehicle")
        return False
    
    return True

def test_statistics():
    """Test 4: Get system statistics"""
    print("\n[TEST 4] System Statistics")
    print("-" * 50)
    
    client = GPSAPIClient("http://localhost:5000")
    
    stats = client.get_stats()
    
    if stats:
        print(f"✅ Statistics retrieved")
        print(f"   Total vehicles: {stats.get('total_vehicles', 0)}")
        print(f"   Ambulances: {stats.get('ambulances', 0)}")
        print(f"   Cars: {stats.get('cars', 0)}")
        print(f"   Average speed: {stats.get('average_speed', 0):.2f} m/s")
        
        statuses = stats.get('statuses', {})
        for status, count in statuses.items():
            print(f"   {status}: {count}")
        
        return True
    else:
        print(f"❌ Could not retrieve statistics")
        return False

def test_gps_source():
    """Test 5: GPS data source integration"""
    print("\n[TEST 5] GPS Data Source (APIGPSSource)")
    print("-" * 50)
    
    api_source = APIGPSSource("http://localhost:5000")
    
    if not api_source.is_connected():
        print("❌ Cannot connect to API GPS source")
        return False
    
    print("✅ Connected to API GPS source")
    
    # Get vehicles
    vehicles = api_source.get_vehicles()
    count = len(vehicles)
    
    if count > 0:
        print(f"✅ Retrieved {count} vehicles from GPS source")
        
        # Show first 3 vehicles
        for i, (vid, pos) in enumerate(list(vehicles.items())[:3]):
            print(f"   {vid}: ({pos.latitude:.4f}, {pos.longitude:.4f}), "
                  f"Speed: {pos.speed:.1f} m/s, Type: {pos.vehicle_type}")
        
        return True
    else:
        print(f"❌ No vehicles found in GPS source")
        return False

def test_distance_calculation():
    """Test 6: Haversine distance calculation"""
    print("\n[TEST 6] Distance Calculation")
    print("-" * 50)
    
    from gps_source import VehiclePosition
    
    # Two points in Vienna
    p1 = VehiclePosition("test1", 48.2081, 16.3738)
    p2 = VehiclePosition("test2", 48.2100, 16.3738)
    
    distance = p1.distance_to(p2)
    
    # Expected: ~2.1 km
    if 2000 < distance < 2500:
        print(f"✅ Distance calculation working")
        print(f"   Distance between points: {distance:.1f} meters")
        print(f"   Expected: ~2111 meters")
        return True
    else:
        print(f"❌ Distance calculation incorrect: {distance:.1f} m")
        return False

def run_all_tests():
    """Run all integration tests"""
    print("=" * 70)
    print("GPS API SYSTEM - INTEGRATION TEST SUITE")
    print("=" * 70)
    
    results = {}
    
    # Test 1: API Health
    results["API Health"] = test_api_health()
    if not results["API Health"]:
        print("\n" + "=" * 70)
        print("STOPPING TESTS - API server is not responding!")
        print("Start the API server with: python gps_api_server.py")
        print("=" * 70)
        return False
    
    # Test 2: Client Operations
    results["Client Operations"] = test_client_basic()
    
    # Test 3: Get Vehicles
    results["Get Vehicles"] = test_get_vehicles()
    
    # Test 4: Statistics
    results["Statistics"] = test_statistics()
    
    # Test 5: GPS Source
    results["GPS Source"] = test_gps_source()
    
    # Test 6: Distance Calculation
    results["Distance Calculation"] = test_distance_calculation()
    
    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("=" * 70)
    print(f"Result: {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is ready for use.")
        print("\nNext steps:")
        print("  1. Keep API server running: python gps_api_server.py")
        print("  2. Start priority system: python emergency_priority_api_mode.py")
        print("  3. Send real vehicle data to the API")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Review errors above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
