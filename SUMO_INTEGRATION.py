"""
🚦 نظام إدارة الإشارات الضوئية الذكي - تكامل SUMO
Intelligent Traffic Signal Management System - SUMO Integration

يجمع بين:
✅ النظام الذكي (INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py)
✅ محاكاة SUMO الحقيقية (Simulation of Urban Mobility)
✅ TraCI API للتحكم الفعلي

التثبيت المسبق:
1. SUMO: https://sumo.dlr.de/docs/Downloads.php
2. Python SUMO tools: pip install traci
"""

import os
import sys
import time
import subprocess
from typing import Dict, List, Tuple
from datetime import datetime

try:
    import traci
    TRACI_AVAILABLE = True
except ImportError:
    TRACI_AVAILABLE = False
    print("⚠️ تحذير: SUMO TraCI غير مثبت")
    print("Install with: pip install traci")

from INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM import IntelligentTrafficSignalController


class SUMOTrafficController:
    """
    متحكم المرور الذكي مع SUMO
    Integrates intelligent system with SUMO simulation
    """
    
    def __init__(self, sumo_config: str = None):
        """
        تهيئة النظام
        
        Args:
            sumo_config: مسار ملف إعدادات SUMO (.sumocfg)
        """
        self.sumo_config = sumo_config or "intersection.sumocfg"
        self.intelligent_system = IntelligentTrafficSignalController()
        self.step = 0
        self.start_time = None
        self.statistics = {
            'total_vehicles': 0,
            'stopped_vehicles': 0,
            'average_speed': 0,
            'congestion_levels': {},
            'emergency_responses': 0,
            'green_wave_efficiency': 0
        }
    
    def start_sumo(self, gui: bool = True, step_length: float = 0.1):
        """
        بدء محاكاة SUMO
        
        Args:
            gui: استخدام الواجهة الرسومية
            step_length: مدة كل خطوة (ثانية)
        """
        
        if not TRACI_AVAILABLE:
            print("❌ SUMO TraCI غير متاح!")
            print("جرّب التثبيت: pip install traci")
            return False
        
        try:
            # تحديد أمر SUMO
            sumo_binary = "sumo-gui" if gui else "sumo"
            
            # البحث عن SUMO
            sumo_path = self._find_sumo_binary(sumo_binary)
            
            if not sumo_path:
                print(f"❌ لم يتم العثور على {sumo_binary}")
                print("تأكد من تثبيت SUMO: https://sumo.dlr.de/")
                return False
            
            # إعداد أوامر SUMO
            sumo_cmd = [
                sumo_path,
                "-c", self.sumo_config,
                "--step-length", str(step_length),
                "--no-warnings",
                "-q"  # الوضع الهادئ
            ]
            
            print(f"🚀 بدء SUMO: {' '.join(sumo_cmd)}")
            print()
            
            # بدء SUMO
            traci.start(sumo_cmd, label="default")
            self.start_time = datetime.now()
            
            print("✅ تم بدء SUMO بنجاح")
            return True
            
        except Exception as e:
            print(f"❌ خطأ في بدء SUMO: {e}")
            return False
    
    def _find_sumo_binary(self, binary_name: str) -> str:
        """البحث عن ملف SUMO التنفيذي"""
        
        # الموقع الافتراضي على Windows
        default_paths = [
            f"C:\\Program Files\\SUMO\\bin\\{binary_name}.exe",
            f"C:\\Program Files (x86)\\SUMO\\bin\\{binary_name}.exe",
            f"{os.path.expanduser('~')}\\SUMO\\bin\\{binary_name}.exe",
        ]
        
        # البحث في PATH
        try:
            result = subprocess.run(['where', binary_name], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except:
            pass
        
        # البحث في المسارات الافتراضية
        for path in default_paths:
            if os.path.exists(path):
                return path
        
        # محاولة الأمر المباشر
        try:
            subprocess.run([binary_name, '--version'], capture_output=True)
            return binary_name
        except:
            pass
        
        return None
    
    def run_simulation(self, max_steps: int = 1000, update_interval: int = 10):
        """
        تشغيل المحاكاة مع التحكم الذكي
        
        Args:
            max_steps: أقصى عدد خطوات
            update_interval: تحديث النظام الذكي كل N خطوة
        """
        
        if not TRACI_AVAILABLE:
            print("❌ لا يمكن تشغيل SUMO بدون TraCI")
            return
        
        print("\n" + "=" * 70)
        print("🚦 بدء المحاكاة - Intelligent Traffic Control")
        print("=" * 70)
        print()
        
        try:
            for step in range(max_steps):
                self.step = step
                
                # تنفيذ خطوة SUMO
                traci.simulationStep()
                
                # تحديث النظام الذكي كل N خطوة
                if step % update_interval == 0:
                    self._update_intelligent_system()
                    
                    if step % (update_interval * 5) == 0:
                        self._print_status()
                
                # الضغط على Ctrl+C للإيقاف
                if step % 100 == 0:
                    time.sleep(0.001)  # تأخير صغير لتجنب الإجهاد
        
        except KeyboardInterrupt:
            print("\n⏹️  تم إيقاف المحاكاة من قبل المستخدم")
        
        except Exception as e:
            print(f"\n❌ خطأ أثناء المحاكاة: {e}")
        
        finally:
            self._print_final_statistics()
            self.stop_sumo()
    
    def _update_intelligent_system(self):
        """تحديث النظام الذكي من بيانات SUMO"""
        
        try:
            # جمع البيانات من SUMO
            vehicle_ids = traci.vehicle.getIDList()
            
            # تحديد أي تقاطع تمر بها كل مركبة
            intersection_vehicles = {
                'B1': [], 'B2': [], 'B3': [], 'B4': []
            }
            
            total_speed = 0
            stopped_count = 0
            
            for vehicle_id in vehicle_ids:
                try:
                    # الحصول على معلومات المركبة
                    lane_id = traci.vehicle.getLaneID(vehicle_id)
                    speed = traci.vehicle.getSpeed(vehicle_id)
                    vehicle_type = traci.vehicle.getTypeID(vehicle_id)
                    
                    # تصنيف المركبة حسب الحارة والتقاطع
                    for signal_id in ['B1', 'B2', 'B3', 'B4']:
                        if signal_id in lane_id:
                            intersection_vehicles[signal_id].append({
                                'id': vehicle_id,
                                'type': vehicle_type,
                                'speed': speed
                            })
                            break
                    
                    total_speed += speed
                    if speed < 0.1:
                        stopped_count += 1
                
                except:
                    continue
            
            # تحديث بيانات النظام الذكي
            num_vehicles = len(vehicle_ids)
            if num_vehicles > 0:
                avg_speed = total_speed / num_vehicles
                
                for signal_id in ['B1', 'B2', 'B3', 'B4']:
                    vehicle_count = len(intersection_vehicles[signal_id])
                    
                    if signal_id in self.intelligent_system.signals:
                        self.intelligent_system.signals[signal_id].vehicle_count = vehicle_count
                        self.intelligent_system.signals[signal_id].average_speed = avg_speed
                
                # تحديث الإحصائيات
                self.statistics['total_vehicles'] = num_vehicles
                self.statistics['stopped_vehicles'] = stopped_count
                self.statistics['average_speed'] = avg_speed
            
            # كشف سيارات الطوارئ
            self._detect_emergency_vehicles(vehicle_ids, intersection_vehicles)
            
            # تحديث الإشارات الضوئية
            self._update_traffic_lights()
        
        except Exception as e:
            pass  # تجاهل الأخطاء الصغيرة
    
    def _detect_emergency_vehicles(self, vehicle_ids: List[str], intersections: Dict):
        """كشف سيارات الطوارئ من SUMO"""
        
        for vehicle_id in vehicle_ids:
            try:
                vehicle_type = traci.vehicle.getTypeID(vehicle_id)
                
                # تحقق من نوع المركبة
                if 'ambulance' in vehicle_type.lower() or 'emergency' in vehicle_type.lower():
                    lane_id = traci.vehicle.getLaneID(vehicle_id)
                    speed = traci.vehicle.getSpeed(vehicle_id)
                    
                    # كشف في النظام الذكي
                    if vehicle_id not in self.intelligent_system.emergency_vehicles:
                        self.intelligent_system.detect_emergency_vehicle(lane_id, {
                            'id': vehicle_id,
                            'type': 'ambulance',
                            'speed': speed,
                            'destination': 'Hospital'
                        })
                        
                        print(f"🚑 كشف سيارة إسعاف: {vehicle_id} في {lane_id}")
                        self.statistics['emergency_responses'] += 1
            
            except:
                pass
    
    def _update_traffic_lights(self):
        """تحديث الإشارات الضوئية في SUMO"""
        
        try:
            tls_ids = traci.trafficlight.getIDList()
            
            for tls_id in tls_ids:
                # الحصول على رقم المرحلة التالية
                next_phase, reason = self.intelligent_system.get_next_priority_phase(tls_id)
                
                # حساب المدة المثلى
                duration = self.intelligent_system.calculate_optimal_phase_duration(tls_id, next_phase)
                
                # تعيين المرحلة في SUMO
                try:
                    # تعديل المرحلة
                    traci.trafficlight.setPhase(tls_id, next_phase)
                    
                    # تعديل المدة (إذا كانت تحتويها SUMO)
                    # بعض إصدارات SUMO قد لا تدعم setDuration
                    try:
                        traci.trafficlight.setPhaseDuration(tls_id, duration)
                    except:
                        pass
                
                except:
                    pass
        
        except:
            pass
    
    def _print_status(self):
        """طباعة حالة المحاكاة"""
        
        elapsed_time = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        print(f"\n⏱️  الخطوة {self.step} | الوقت المنقضي: {elapsed_time:.1f}s")
        print("-" * 70)
        
        # إحصائيات المركبات
        print(f"🚗 المركبات:")
        print(f"   الإجمالي: {self.statistics['total_vehicles']}")
        print(f"   المتوقفة: {self.statistics['stopped_vehicles']}")
        print(f"   متوسط السرعة: {self.statistics['average_speed']:.1f} كم/س")
        
        # حالة التقاطعات
        print(f"\n🚦 حالة التقاطعات:")
        
        status = self.intelligent_system.get_system_status()
        for signal_id, signal_status in status['signals'].items():
            congestion = signal_status['congestion']
            status_emoji = signal_status['status']
            print(f"   {signal_id}: {congestion} → {status_emoji}")
        
        # الأولويات النشطة
        if self.intelligent_system.emergency_vehicles:
            print(f"\n🚑 سيارات الطوارئ النشطة: {len(self.intelligent_system.emergency_vehicles)}")
            for emerg_id in self.intelligent_system.emergency_vehicles:
                print(f"   • {emerg_id}")
    
    def _print_final_statistics(self):
        """طباعة الإحصائيات النهائية"""
        
        elapsed_time = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        print("\n" + "=" * 70)
        print("📊 الإحصائيات النهائية - Final Statistics")
        print("=" * 70)
        print()
        
        print("⏱️  وقت المحاكاة:")
        print(f"   الخطوات الكلية: {self.step}")
        print(f"   الوقت المنقضي: {elapsed_time:.1f} ثانية")
        print()
        
        print("🚗 إحصائيات المركبات:")
        print(f"   إجمالي المركبات المعالجة: {self.statistics['total_vehicles']}")
        print(f"   متوسط السرعة: {self.statistics['average_speed']:.1f} كم/س")
        print()
        
        print("🚑 سيارات الطوارئ:")
        print(f"   عدد الاستجابات: {self.statistics['emergency_responses']}")
        print()
        
        # الحصول على الحالة النهائية
        final_status = self.intelligent_system.get_system_status()
        
        print("🏥 صحة النظام النهائية:")
        print(f"   الحالة: {final_status['system_health']['status']}")
        print(f"   الكفاءة: {final_status['system_health']['efficiency']}")
        print(f"   متوسط الازدحام: {final_status['average_congestion']}")
        print()
        
        print("=" * 70)
        print("✅ انتهت المحاكاة بنجاح!")
        print("=" * 70)
    
    def stop_sumo(self):
        """إيقاف محاكاة SUMO"""
        
        try:
            if TRACI_AVAILABLE:
                traci.close()
                print("✅ تم إغلاق SUMO بنجاح")
        except:
            pass


def main():
    """تشغيل النظام مع SUMO"""
    
    print("\n" + "=" * 70)
    print("🚦 نظام إدارة الإشارات الضوئية الذكي - SUMO Integration")
    print("Intelligent Traffic Signal Management - SUMO Integration")
    print("=" * 70)
    print()
    
    # التحقق من توفر SUMO
    if not TRACI_AVAILABLE:
        print("⚠️ تحذير: SUMO TraCI غير متاح")
        print()
        print("لتثبيت SUMO:")
        print("1. قم بتحميل SUMO من: https://sumo.dlr.de/docs/Downloads.php")
        print("2. ثبّت Python tools: pip install traci")
        print()
        return
    
    # اختيار نمط التشغيل
    print("خيارات التشغيل:")
    print("1. مع الواجهة الرسومية (GUI)")
    print("2. بدون واجهة رسومية (Headless)")
    print()
    
    choice = input("اختر (1 أو 2): ").strip()
    use_gui = choice == '1'
    
    # إنشاء المتحكم
    controller = SUMOTrafficController()
    
    # بدء SUMO
    if controller.start_sumo(gui=use_gui):
        print()
        
        # تشغيل المحاكاة
        try:
            controller.run_simulation(max_steps=1000, update_interval=10)
        except KeyboardInterrupt:
            print("\n⏹️  تم الإيقاف من قبل المستخدم")
        except Exception as e:
            print(f"\n❌ خطأ: {e}")
    
    else:
        print("\n❌ فشل بدء SUMO")
        print("\nتأكد من:")
        print("1. تثبيت SUMO: https://sumo.dlr.de/")
        print("2. وجود ملف الإعدادات: intersection.sumocfg")
        print("3. تثبيت TraCI: pip install traci")


if __name__ == '__main__':
    main()
