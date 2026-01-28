#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🚦 نظام إدارة المرور الذكي - تكامل SUMO
🔴 Intelligent Traffic Management System - SUMO Integration

يجمع النظام الذكي مع محاكاة SUMO الواقعية
Combines intelligent traffic system with realistic SUMO simulation

استخدام / Usage:
  python SUMO_TRAFFIC_INTEGRATION.py --mode gui
  python SUMO_TRAFFIC_INTEGRATION.py --mode headless
"""

import os
import sys
import time
import subprocess
import argparse
from datetime import datetime
from pathlib import Path

try:
    import traci
    TRACI_AVAILABLE = True
except ImportError:
    TRACI_AVAILABLE = False
    print("⚠️ Warning: TraCI not installed. Install with: pip install traci")


class TrafficMetrics:
    """📊 حساب مقاييس المرور"""
    
    def __init__(self):
        self.total_stops = {}
        self.total_wait_time = {}
        self.vehicle_history = {}
        self.ambulance_detections = []
        self.priority_activations = []
        self.emergency_delays = {}
    
    def update_metrics(self):
        """تحديث المقاييس من SUMO"""
        
        if not TRACI_AVAILABLE:
            return
        
        try:
            vehicle_ids = traci.vehicle.getIDList()
            
            for vid in vehicle_ids:
                # تتبع المركبات
                if vid not in self.vehicle_history:
                    self.vehicle_history[vid] = {
                        'type': traci.vehicle.getTypeID(vid),
                        'stops': 0,
                        'wait_time': 0,
                        'distance': 0,
                        'stopped': False,
                        'start_time': time.time()
                    }
                
                # الحصول على البيانات الحالية
                speed = traci.vehicle.getSpeed(vid)
                distance = traci.vehicle.getDistance(vid)
                lane = traci.vehicle.getLaneID(vid)
                
                history = self.vehicle_history[vid]
                history['distance'] = distance
                
                # حساب الإيقافات
                is_stopped = speed < 0.1
                if is_stopped and not history['stopped']:
                    history['stops'] += 1
                    history['stopped'] = True
                elif not is_stopped and history['stopped']:
                    history['stopped'] = False
                
                # حساب وقت الانتظار
                if is_stopped:
                    history['wait_time'] += 0.1  # 100ms simulation step
        
        except Exception as e:
            pass
    
    def register_ambulance(self, vehicle_id, junction):
        """تسجيل اكتشاف سيارة إسعاف"""
        
        self.ambulance_detections.append({
            'vehicle_id': vehicle_id,
            'junction': junction,
            'timestamp': datetime.now().isoformat(),
            'delay_before': 0,
            'delay_after': 0
        })
    
    def register_priority_activation(self, vehicle_id, junction, new_phase, duration):
        """تسجيل تفعيل الأولوية"""
        
        self.priority_activations.append({
            'vehicle_id': vehicle_id,
            'junction': junction,
            'timestamp': datetime.now().isoformat(),
            'phase': new_phase,
            'duration': duration
        })
    
    def get_summary(self):
        """الحصول على ملخص شامل"""
        
        summary = {
            'total_vehicles': len(self.vehicle_history),
            'total_ambulances': len([v for v in self.vehicle_history.values() 
                                    if v['type'] == 'ambulance']),
            'total_stops': sum(v['stops'] for v in self.vehicle_history.values()),
            'total_wait_time': sum(v['wait_time'] for v in self.vehicle_history.values()),
            'total_distance': sum(v['distance'] for v in self.vehicle_history.values()),
            'ambulance_detections': len(self.ambulance_detections),
            'priority_activations': len(self.priority_activations),
        }
        
        return summary


class SUMOTrafficIntegration:
    """🔗 تكامل نظام المرور الذكي مع SUMO"""
    
    def __init__(self, config_file='intersection.sumocfg', mode='headless'):
        """
        التهيئة
        
        Args:
            config_file: ملف إعدادات SUMO
            mode: 'gui' أو 'headless'
        """
        
        self.config_file = config_file
        self.mode = mode
        self.metrics = TrafficMetrics()
        self.running = False
        
        # تعريف التقاطعات وأولويتها
        self.junctions = {
            'B1': {
                'priority_phase': 0,
                'normal_phase': 1,
                'ambulance_duration': 15
            },
            'B2': {
                'priority_phase': 0,
                'normal_phase': 1,
                'ambulance_duration': 15
            },
            'B3': {
                'priority_phase': 0,
                'normal_phase': 1,
                'ambulance_duration': 15
            }
        }
        
        # حالة الأولويات
        self.priority_states = {
            jid: {
                'active': False,
                'active_ambulance': None,
                'end_time': 0
            }
            for jid in self.junctions
        }
    
    def _find_sumo_binary(self):
        """البحث عن تنفيذ SUMO"""
        
        binary = 'sumo-gui' if self.mode == 'gui' else 'sumo'
        
        try:
            subprocess.run([binary, '--version'], 
                          capture_output=True, 
                          check=True)
            return binary
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass
        
        # محاولة المسارات الشائعة
        common_paths = [
            r'C:\Program Files\SUMO\bin\sumo-gui.exe',
            r'C:\Program Files (x86)\SUMO\bin\sumo-gui.exe',
            r'/usr/bin/sumo-gui',
            r'/opt/sumo/bin/sumo-gui',
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        raise FileNotFoundError(
            f"SUMO binary '{binary}' not found. "
            "Please install SUMO from https://sumo.dlr.de/"
        )
    
    def _validate_config(self):
        """التحقق من ملفات الإعدادات"""
        
        required_files = ['intersection.sumocfg', 'intersection.net.xml', 'routes.xml']
        
        missing = [f for f in required_files if not os.path.exists(f)]
        
        if missing:
            print(f"❌ Missing files: {', '.join(missing)}")
            print(f"   Please create these files first")
            return False
        
        return True
    
    def start_sumo(self):
        """بدء محاكاة SUMO"""
        
        if not TRACI_AVAILABLE:
            print("❌ TraCI not available. Install with: pip install traci")
            return False
        
        if not self._validate_config():
            return False
        
        try:
            print(f"🚀 Starting SUMO ({self.mode} mode)...")
            
            sumo_binary = self._find_sumo_binary()
            
            # For headless mode, use 'sumo' binary; for GUI mode, use 'sumo-gui'
            if self.mode == 'headless':
                sumo_binary = 'sumo'
            else:
                sumo_binary = 'sumo-gui'
            
            sumo_cmd = [
                sumo_binary,
                '-c', self.config_file,
                '--start',
                '--quit-on-end',
            ]
            
            traci.start(sumo_cmd, label='sumo')
            
            print("✅ SUMO started successfully")
            self.running = True
            return True
        
        except Exception as e:
            print(f"❌ Error starting SUMO: {e}")
            return False
    
    def _detect_ambulances(self):
        """🚑 كشف المركبات الإسعافية القريبة من التقاطعات"""
        
        if not self.running:
            return {}
        
        ambulances = {}
        
        try:
            vehicle_ids = traci.vehicle.getIDList()
            
            for vid in vehicle_ids:
                # التحقق من نوع المركبة
                vtype = traci.vehicle.getTypeID(vid)
                if 'ambulance' not in vtype.lower():
                    continue
                
                lane = traci.vehicle.getLaneID(vid)
                speed = traci.vehicle.getSpeed(vid)
                distance = traci.vehicle.getLanePosition(vid)
                
                # استخراج معرّف التقاطع من اسم الممر
                # مثال: "B1B2_0" → "B1" أو "B2"
                for jid in self.junctions:
                    if jid in lane:
                        if jid not in ambulances:
                            ambulances[jid] = []
                        
                        ambulances[jid].append({
                            'id': vid,
                            'lane': lane,
                            'speed': speed,
                            'distance': distance
                        })
        
        except Exception as e:
            pass
        
        return ambulances
    
    def _update_traffic_lights(self, ambulances):
        """🚦 تحديث إشارات المرور لإعطاء الأولوية"""
        
        if not self.running or not TRACI_AVAILABLE:
            return
        
        current_time = time.time()
        
        try:
            # إعادة تعيين الأولويات المنتهية
            for jid, state in self.priority_states.items():
                if state['active'] and current_time >= state['end_time']:
                    # العودة للمرحلة العادية
                    normal_phase = self.junctions[jid]['normal_phase']
                    traci.trafficlight.setPhase(jid, normal_phase)
                    
                    state['active'] = False
                    state['active_ambulance'] = None
                    print(f"🚦 [B{jid[-1]}] Priority ended, returning to normal")
            
            # معالجة المركبات الإسعافية الجديدة
            for jid, ambs in ambulances.items():
                if not ambs:
                    continue
                
                # البحث عن أقرب مركبة إسعافية
                closest = min(ambs, key=lambda a: a['distance'])
                
                state = self.priority_states[jid]
                
                # تفعيل الأولوية إذا لم تكن نشطة
                if not state['active']:
                    priority_phase = self.junctions[jid]['priority_phase']
                    duration = self.junctions[jid]['ambulance_duration']
                    
                    traci.trafficlight.setPhase(jid, priority_phase)
                    
                    state['active'] = True
                    state['active_ambulance'] = closest['id']
                    state['end_time'] = current_time + duration
                    
                    print(f"🚑 [{jid}] Priority activated for {closest['id']}")
                    print(f"   ├─ Speed: {closest['speed']:.1f} m/s")
                    print(f"   ├─ Distance: {closest['distance']:.1f} m")
                    print(f"   └─ Duration: {duration}s")
                    
                    self.metrics.register_priority_activation(
                        closest['id'], jid, priority_phase, duration
                    )
        
        except Exception as e:
            pass
    
    def run_simulation(self, max_steps=1000, verbose=True):
        """تشغيل المحاكاة"""
        
        if not self.start_sumo():
            return False
        
        try:
            print(f"\n{'='*70}")
            print(f"🚗 Simulation running... (max {max_steps} steps)")
            print(f"{'='*70}\n")
            
            step = 0
            last_report = 0
            
            while step < max_steps:
                # خطوة المحاكاة
                traci.simulationStep()
                
                # كشف المركبات الإسعافية
                ambulances = self._detect_ambulances()
                
                # تحديث إشارات المرور
                self._update_traffic_lights(ambulances)
                
                # تحديث المقاييس
                self.metrics.update_metrics()
                
                # التقارير الدورية
                if verbose and step % 100 == 0 and step > last_report:
                    self._print_status(step)
                    last_report = step
                
                step += 1
                
                # تأخير المحاكاة
                time.sleep(0.01)
            
            # الإغلاق
            traci.close()
            self.running = False
            
            print(f"\n{'='*70}")
            print(f"✅ Simulation completed")
            print(f"{'='*70}")
            
            self._print_final_statistics()
            return True
        
        except Exception as e:
            print(f"\n❌ Error during simulation: {e}")
            try:
                traci.close()
            except:
                pass
            return False
    
    def _print_status(self, step):
        """طباعة حالة المحاكاة الحالية"""
        
        if not self.running:
            return
        
        try:
            vehicle_count = len(traci.vehicle.getIDList())
            
            print(f"Step {step:4d} | Vehicles: {vehicle_count:3d} | ", end='')
            
            # حالة الأولويات
            active_priorities = [j for j, s in self.priority_states.items() 
                               if s['active']]
            
            if active_priorities:
                print(f"🚑 Priorities: {', '.join(active_priorities)}")
            else:
                print(f"🚦 Normal operation")
        
        except:
            pass
    
    def _print_final_statistics(self):
        """طباعة الإحصائيات النهائية"""
        
        metrics = self.metrics.get_summary()
        
        print(f"\n{'='*70}")
        print(f"📊 Final Statistics")
        print(f"{'='*70}\n")
        
        print(f"Total Vehicles: {metrics['total_vehicles']}")
        print(f"Ambulances: {metrics['total_ambulances']}")
        print(f"Total Stops: {metrics['total_stops']}")
        print(f"Total Wait Time: {metrics['total_wait_time']:.1f} seconds")
        print(f"Total Distance: {metrics['total_distance']:.1f} meters")
        print()
        print(f"Ambulance Detections: {metrics['ambulance_detections']}")
        print(f"Priority Activations: {metrics['priority_activations']}")
        print()
        
        # حساب المتوسطات
        if metrics['total_vehicles'] > 0:
            avg_stops = metrics['total_stops'] / metrics['total_vehicles']
            avg_wait = metrics['total_wait_time'] / metrics['total_vehicles']
            
            print(f"Average Stops per Vehicle: {avg_stops:.2f}")
            print(f"Average Wait Time per Vehicle: {avg_wait:.2f} seconds")
        
        print()


def main():
    """البرنامج الرئيسي"""
    
    parser = argparse.ArgumentParser(
        description='🚦 Intelligent Traffic Management System - SUMO Integration'
    )
    parser.add_argument('--mode', choices=['gui', 'headless'], default='headless',
                       help='SUMO simulation mode (default: headless)')
    parser.add_argument('--config', default='intersection.sumocfg',
                       help='SUMO config file (default: intersection.sumocfg)')
    parser.add_argument('--steps', type=int, default=1000,
                       help='Maximum simulation steps (default: 1000)')
    parser.add_argument('--verbose', action='store_true',
                       help='Verbose output (default: False)')
    
    args = parser.parse_args()
    
    print("\n" + "="*70)
    print("🚦 Intelligent Traffic Management System")
    print("   SUMO Integration")
    print("="*70)
    print()
    
    # إنشاء مثيل التكامل
    integration = SUMOTrafficIntegration(
        config_file=args.config,
        mode=args.mode
    )
    
    # تشغيل المحاكاة
    success = integration.run_simulation(
        max_steps=args.steps,
        verbose=args.verbose or args.mode == 'gui'
    )
    
    if success:
        print("\n✅ Integration completed successfully")
        return 0
    else:
        print("\n❌ Integration failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
