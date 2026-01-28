#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Quick demo of the traffic signal system
"""

import sys
import os

# Set encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'

# Now run the main system
from INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM import IntelligentTrafficSignalController

print("=" * 70)
print("Traffic Signal Management System")
print("=" * 70)
print()

# Create system
system = IntelligentTrafficSignalController()

# Update data
system.signals['B1'].vehicle_count = 140
system.signals['B1'].average_speed = 15
system.signals['B2'].vehicle_count = 100
system.signals['B2'].average_speed = 20
system.signals['B3'].vehicle_count = 110
system.signals['B3'].average_speed = 22
system.signals['B4'].vehicle_count = 150
system.signals['B4'].average_speed = 12

# Detect emergency
print("Detecting emergency vehicle...")
system.detect_emergency_vehicle('A1B1_0', {
    'id': 'ambulance_001',
    'type': 'ambulance',
    'speed': 60,
    'destination': 'Hospital',
    'distance_to_destination': 2500
})
print()

# Manage route
print("Managing emergency route...")
adjustments = system.manage_emergency_route('ambulance_001')
print(f"Route adjustments: {len(adjustments)} intersections")
print()

# Get status
status = system.get_system_status()

print("System Status:")
print(f"  Total vehicles: {status['total_vehicles']}")
print(f"  Average congestion: {status['average_congestion']}")
print(f"  System health: {status['system_health']['status']}")
print(f"  Efficiency: {status['system_health']['efficiency']}")
print()

print("Intersection Status:")
for signal_id, signal_status in status['signals'].items():
    print(f"  {signal_id}: Congestion={signal_status['congestion']}, Status={signal_status['status']}")
print()

print("Recommendations:")
for i, rec in enumerate(status['recommendations'][:3], 1):
    print(f"  {i}. {rec}")
print()

print("=" * 70)
print("Demo completed successfully!")
print("=" * 70)
