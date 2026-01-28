#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dynamic Lookahead Distance Calculation Test
"""

# Dynamic Lookahead Distance Configuration
BASE_LOOKAHEAD = 100.0      # Base lookahead distance (meters)
SPEED_MULTIPLIER = 3.0      # Speed multiplier
MIN_LOOKAHEAD = 50.0        # Minimum lookahead distance
MAX_LOOKAHEAD = 200.0       # Maximum lookahead distance

def calculate_lookahead_distance(speed):
    """Calculate lookahead distance based on speed"""
    lookahead = BASE_LOOKAHEAD + (speed * SPEED_MULTIPLIER)
    return max(MIN_LOOKAHEAD, min(lookahead, MAX_LOOKAHEAD))

# Test different speed values
test_speeds = [0, 5, 10, 15, 20, 25, 30, 40, 50]

print("=" * 60)
print("Dynamic Lookahead Distance Test")
print("=" * 60)
print(f"{'Speed (m/s)':^15} | {'Lookahead Distance (m)':^25}")
print("-" * 60)

for speed in test_speeds:
    lookahead = calculate_lookahead_distance(speed)
    print(f"{speed:^15.1f} | {lookahead:^25.1f}")

print("=" * 60)
print(f"\nSettings:")
print(f"  BASE_LOOKAHEAD: {BASE_LOOKAHEAD} m")
print(f"  SPEED_MULTIPLIER: {SPEED_MULTIPLIER}")
print(f"  MIN_LOOKAHEAD: {MIN_LOOKAHEAD} m")
print(f"  MAX_LOOKAHEAD: {MAX_LOOKAHEAD} m")
print(f"\nFormula: lookahead = {BASE_LOOKAHEAD} + (speed × {SPEED_MULTIPLIER})")
print(f"         with range constraint between {MIN_LOOKAHEAD} and {MAX_LOOKAHEAD} m")
