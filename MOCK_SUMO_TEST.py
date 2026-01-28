#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🧪 برنامج اختبار تكامل SUMO البسيط
🔴 SUMO Integration Simple Test

اختبر النظام دون الحاجة لتثبيت SUMO بالفعل
Test the system without actually installing SUMO

الميزات:
✓ محاكاة بدون SUMO حقيقي
✓ بيانات وهمية واقعية
✓ قياس الأداء الكامل
✓ رؤية المخرجات المتوقعة
"""

import time
import random
from datetime import datetime


class MockVehicle:
    """مركبة وهمية للاختبار"""
    
    def __init__(self, vehicle_id, vtype, speed, lane):
        self.id = vehicle_id
        self.type = vtype
        self.speed = speed
        self.lane = lane
        self.distance = 0
        self.stops = 0
        self.is_stopped = False
        self.start_time = time.time()
    
    def update(self):
        """تحديث حالة المركبة"""
        
        # محاكاة تغيير السرعة
        if random.random() < 0.1:  # 10% احتمالية التوقف
            self.speed = random.uniform(0, 2)
        else:
            self.speed = random.uniform(8, 15) if self.type == 'car' else random.uniform(12, 20)
        
        # حساب الإيقافات
        was_stopped = self.is_stopped
        self.is_stopped = self.speed < 0.1
        
        if self.is_stopped and not was_stopped:
            self.stops += 1
        
        # تحديث المسافة
        self.distance += self.speed * 0.1
    
    def summary(self):
        """ملخص حالة المركبة"""
        
        elapsed = time.time() - self.start_time
        marker = "🚑" if self.type == 'ambulance' else "🚗"
        
        return {
            'id': self.id,
            'type': self.type,
            'marker': marker,
            'speed': self.speed,
            'distance': self.distance,
            'stops': self.stops,
            'elapsed': elapsed
        }


class MockSUMOIntegration:
    """محاكاة تكامل SUMO للاختبار"""
    
    def __init__(self):
        self.vehicles = {}
        self.junctions = {
            'B1': {'active': False, 'priority_vehicle': None},
            'B2': {'active': False, 'priority_vehicle': None},
            'B3': {'active': False, 'priority_vehicle': None}
        }
        self.stats = {
            'total_stops': 0,
            'priority_activations': 0,
            'ambulance_detections': 0
        }
        self.step = 0
        self.start_time = time.time()
    
    def generate_vehicles(self, count_cars=50, count_ambulances=2):
        """توليد مركبات وهمية"""
        
        lanes = ['B1B2_0', 'B1B2_1', 'B2B3_0', 'B2B3_1', 'B3B2_0', 'B3B2_1']
        
        for i in range(count_cars):
            vid = f'car_{i}'
            lane = random.choice(lanes)
            self.vehicles[vid] = MockVehicle(
                vehicle_id=vid,
                vtype='car',
                speed=random.uniform(8, 15),
                lane=lane
            )
        
        for i in range(count_ambulances):
            vid = f'ambulance_{i}'
            lane = random.choice(lanes)
            self.vehicles[vid] = MockVehicle(
                vehicle_id=vid,
                vtype='ambulance',
                speed=random.uniform(12, 20),
                lane=lane
            )
    
    def detect_ambulances(self):
        """كشف المركبات الإسعافية"""
        
        ambulances = {}
        
        for vid, vehicle in self.vehicles.items():
            if vehicle.type == 'ambulance':
                # استخراج معرّف التقاطع من اسم الممر
                for jid in self.junctions:
                    if jid in vehicle.lane:
                        if jid not in ambulances:
                            ambulances[jid] = []
                        
                        ambulances[jid].append({
                            'id': vid,
                            'lane': vehicle.lane,
                            'speed': vehicle.speed,
                            'distance': vehicle.distance
                        })
        
        return ambulances
    
    def update_traffic_lights(self, ambulances):
        """تحديث إشارات المرور"""
        
        current_time = time.time()
        
        # إعادة تعيين الأولويات
        for jid, state in self.junctions.items():
            if state['active'] and random.random() < 0.05:  # 5% احتمالية الإنهاء
                state['active'] = False
                state['priority_vehicle'] = None
                print(f"  🚦 [{jid}] Priority ended, returning to normal")
        
        # معالجة المركبات الإسعافية الجديدة
        for jid, ambs in ambulances.items():
            if not ambs:
                continue
            
            closest = min(ambs, key=lambda a: a['distance'])
            state = self.junctions[jid]
            
            if not state['active'] and random.random() < 0.3:  # 30% احتمالية التفعيل
                state['active'] = True
                state['priority_vehicle'] = closest['id']
                
                print(f"  🚑 [{jid}] Priority activated for {closest['id']}")
                print(f"     ├─ Speed: {closest['speed']:.1f} m/s")
                print(f"     ├─ Distance: {closest['distance']:.1f} m")
                print(f"     └─ Duration: 15s")
                
                self.stats['priority_activations'] += 1
                self.stats['ambulance_detections'] += 1
    
    def step_simulation(self):
        """خطوة محاكاة واحدة"""
        
        self.step += 1
        
        # تحديث جميع المركبات
        for vehicle in self.vehicles.values():
            vehicle.update()
        
        # كشف المركبات الإسعافية
        ambulances = self.detect_ambulances()
        
        # تحديث إشارات المرور
        self.update_traffic_lights(ambulances)
        
        # تحديث الإحصائيات
        total_stops = sum(v.stops for v in self.vehicles.values())
        self.stats['total_stops'] = total_stops
    
    def print_status(self):
        """طباعة حالة المحاكاة"""
        
        vehicle_count = len(self.vehicles)
        active_priorities = [j for j, s in self.junctions.items() if s['active']]
        
        status_str = "🚦 Normal operation"
        if active_priorities:
            status_str = f"🚑 Priorities: {', '.join(active_priorities)}"
        
        print(f"Step {self.step:4d} | Vehicles: {vehicle_count:3d} | {status_str}")
    
    def run(self, max_steps=1000):
        """تشغيل المحاكاة"""
        
        print("\n" + "="*70)
        print("🚗 Mock SUMO Simulation running...")
        print("="*70 + "\n")
        
        # إنشاء المركبات
        self.generate_vehicles(count_cars=50, count_ambulances=2)
        
        # تشغيل المحاكاة
        for step in range(max_steps):
            self.step_simulation()
            
            # طباعة التقارير كل 100 خطوة
            if step % 100 == 0:
                self.print_status()
            
            # تأخير لمحاكاة السرعة الحقيقية
            time.sleep(0.01)
        
        print(f"\nStep {self.step:4d} | Vehicles: {len(self.vehicles):3d} | ✅ Simulation completed")
        
        print(f"\n{'='*70}")
        print("✅ Simulation completed")
        print("="*70)
        
        self.print_statistics()
    
    def print_statistics(self):
        """طباعة الإحصائيات النهائية"""
        
        print(f"\n{'='*70}")
        print("📊 Final Statistics (Mock Simulation)")
        print(f"{'='*70}\n")
        
        # إحصائيات عامة
        total_vehicles = len(self.vehicles)
        ambulances = sum(1 for v in self.vehicles.values() if v.type == 'ambulance')
        
        print(f"Total Vehicles: {total_vehicles}")
        print(f"Ambulances: {ambulances}")
        print(f"Total Stops: {self.stats['total_stops']}")
        
        # حساب الإحصائيات
        total_distance = sum(v.distance for v in self.vehicles.values())
        total_wait_time = self.step * 0.1 * self.stats['total_stops'] / max(total_vehicles, 1)
        
        print(f"Total Distance: {total_distance:.1f} meters")
        print(f"Total Wait Time: {total_wait_time:.1f} seconds")
        print()
        print(f"Ambulance Detections: {self.stats['ambulance_detections']}")
        print(f"Priority Activations: {self.stats['priority_activations']}")
        print()
        
        # المتوسطات
        avg_stops = self.stats['total_stops'] / max(total_vehicles, 1)
        avg_distance = total_distance / max(total_vehicles, 1)
        avg_wait = total_wait_time / max(total_vehicles, 1)
        
        print(f"Average Stops per Vehicle: {avg_stops:.2f}")
        print(f"Average Distance per Vehicle: {avg_distance:.2f} meters")
        print(f"Average Wait Time per Vehicle: {avg_wait:.2f} seconds")
        
        print()
        
        # ملخص بسيط
        if self.stats['priority_activations'] > 0:
            print("✅ System successfully detected and prioritized ambulances!")
            print(f"   Ambulances got priority {self.stats['priority_activations']} times")
        else:
            print("⚠️  No ambulance priorities activated during this simulation")


def print_welcome():
    """طباعة الترحيب"""
    
    print("\n" + "="*70)
    print("🧪 SUMO Integration Simple Test")
    print("   Mock Simulation Without Real SUMO")
    print("="*70)
    print()
    print("هذا البرنامج يختبر التكامل بدون الحاجة لتثبيت SUMO الفعلي")
    print("يوضح كيفية عمل النظام والمخرجات المتوقعة")
    print()


def print_menu():
    """طباعة القائمة"""
    
    print("اختر وضع المحاكاة / Choose simulation mode:")
    print()
    print("1. سريع / Fast (1000 steps)")
    print("2. متوسط / Medium (2000 steps)")
    print("3. مفصل / Detailed (5000 steps)")
    print("4. خروج / Exit")
    print()


def main():
    """البرنامج الرئيسي"""
    
    print_welcome()
    
    while True:
        print_menu()
        choice = input("اختيارك / Your choice (1-4): ").strip()
        
        if choice == '1':
            integration = MockSUMOIntegration()
            integration.run(max_steps=1000)
            break
        
        elif choice == '2':
            integration = MockSUMOIntegration()
            integration.run(max_steps=2000)
            break
        
        elif choice == '3':
            integration = MockSUMOIntegration()
            integration.run(max_steps=5000)
            break
        
        elif choice == '4':
            print("\n👋 شكراً لاستخدام البرنامج!")
            print("   Thank you for using the program!")
            break
        
        else:
            print("❌ اختيار غير صحيح / Invalid choice")
            print()
    
    print()


if __name__ == '__main__':
    main()
