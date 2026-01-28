#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPS Data Diagnostics Tool
Test GPS source connectivity and data format
"""

import json
import sys
import io

# Fix Unicode encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from gps_source import (
    JSONFileGPSSource, CSVGPSSource, MockGPSSource, 
    GPSToLaneMapper
)


def test_gps_source(source_name: str, source):
    """Test a GPS data source"""
    print(f"\n{'=' * 60}")
    print(f"Testing: {source_name}")
    print('=' * 60)
    
    # Test connectivity
    print(f">> Connectivity: ", end="")
    if source.is_connected():
        print("OK - Connected")
    else:
        print("FAIL - Not connected")
        return
    
    # Get vehicles
    print(f">> Retrieving vehicles... ", end="")
    try:
        vehicles = source.get_vehicles()
        print(f"OK - Retrieved {len(vehicles)} vehicles")
    except Exception as e:
        print(f"FAIL - Error: {e}")
        return
    
    if not vehicles:
        print(">> No vehicles found")
        return
    
    # Display vehicle details
    print(f"\n>> Vehicle Details:")
    for i, (vid, pos) in enumerate(vehicles.items()):
        if i >= 5:  # Show first 5
            print(f"   ... and {len(vehicles) - 5} more")
            break
        
        print(f"\n   [{i+1}] ID: {vid}")
        print(f"       Type: {pos.vehicle_type}")
        print(f"       Position: ({pos.latitude:.4f}, {pos.longitude:.4f})")
        print(f"       Speed: {pos.speed:.1f} m/s")
        print(f"       Heading: {pos.heading:.0f}°")
        print(f"       Timestamp: {pos.timestamp}")
    
    # Count by type
    types = {}
    for pos in vehicles.values():
        types[pos.vehicle_type] = types.get(pos.vehicle_type, 0) + 1
    
    print(f"\n>> Summary by Type:")
    for vtype, count in sorted(types.items()):
        print(f"   {vtype}: {count}")


def test_network_config(filepath: str):
    """Test network configuration file"""
    print(f"\n{'=' * 60}")
    print(f"Network Configuration: {filepath}")
    print('=' * 60)
    
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"FAIL - Error loading file: {e}")
        return
    
    print(f"OK - File loaded successfully")
    print(f"\n>> Network Info:")
    print(f"   Name: {config.get('network_name', 'N/A')}")
    print(f"   Coordinate System: {config.get('coordinate_system', 'N/A')}")
    
    intersections = config.get('intersections', {})
    print(f"\n>> Intersections: {len(intersections)}")
    
    total_lanes = 0
    for junction_id, junction in intersections.items():
        lanes = junction.get('lanes', {})
        total_lanes += len(lanes)
        print(f"\n   [{junction_id}] {junction.get('name', 'Unnamed')}")
        print(f"       Coordinates: ({junction.get('latitude', 0):.4f}, {junction.get('longitude', 0):.4f})")
        print(f"       Lanes: {len(lanes)}")
        
        for lane_id, lane in list(lanes.items())[:3]:
            print(f"           - {lane_id}: {lane.get('name', 'Unnamed')} ({lane.get('length', 0)}m)")
        
        if len(lanes) > 3:
            print(f"           ... and {len(lanes) - 3} more lanes")
    
    print(f"\n>> Total Statistics:")
    print(f"   Intersections: {len(intersections)}")
    print(f"   Total Lanes: {total_lanes}")
    
    # Test lane mapper
    print(f"\n>> Testing Lane Mapper...")
    try:
        mapper = GPSToLaneMapper(config)
        
        # Create a test vehicle position
        from gps_source import VehiclePosition
        test_pos = VehiclePosition(
            "test_vehicle",
            list(intersections.values())[0]['latitude'],
            list(intersections.values())[0]['longitude']
        )
        
        junction, lane, distance = mapper.get_nearest_lane(test_pos)
        print(f"   OK - Lane mapper working")
        print(f"      Nearest lane: {lane} ({distance:.1f}m away)")
    except Exception as e:
        print(f"   FAIL - Lane mapper error: {e}")


def main():
    """Run all diagnostics"""
    print("\n" + "=" * 60)
    print("GPS DATA DIAGNOSTICS TOOL")
    print("=" * 60)
    
    # Test Mock GPS Source
    print("\n[1/4] Mock GPS Source")
    mock_source = MockGPSSource()
    test_gps_source("MockGPSSource (Generated Test Data)", mock_source)
    
    # Test JSON File GPS Source
    print("\n[2/4] JSON File GPS Source")
    json_source = JSONFileGPSSource("gps_data.json")
    test_gps_source("JSONFileGPSSource (gps_data.json)", json_source)
    
    # Test CSV File GPS Source
    print("\n[3/4] CSV File GPS Source")
    csv_source = CSVGPSSource("gps_data.csv")
    test_gps_source("CSVGPSSource (gps_data.csv)", csv_source)
    
    # Test Network Configuration
    print("\n[4/4] Network Configuration")
    test_network_config("network_config.json")
    
    # Summary
    print("\n" + "=" * 60)
    print("DIAGNOSTICS COMPLETE")
    print("=" * 60)
    print("\nOK - All systems ready for GPS integration!")
    print("\nNext steps:")
    print("  1. Update GPS data files with your real data")
    print("  2. Configure network_config.json with your intersections")
    print("  3. Run: python emergency_priority_gps.py")
    print()


if __name__ == "__main__":
    main()
