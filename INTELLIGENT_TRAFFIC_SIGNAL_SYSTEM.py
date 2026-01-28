"""
🚦 نظام إدارة الإشارات الضوئية الذكي الشامل
Comprehensive Intelligent Traffic Signal Management System

النظام الذي يدير جميع الإشارات الضوئية في المدينة بذكاء:
- تقليل الازدحام
- تقليل الانغلاقات المرورية
- أولوية الطوارئ والإسعاف
- تنسيق أفقي (Green Wave)
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict
import heapq
from enum import Enum


class VehicleType(Enum):
    """أنواع المركبات"""
    NORMAL = 1.0           # سيارة عادية
    AMBULANCE = 2.5        # سيارة إسعاف
    FIRE_TRUCK = 2.5       # سيارة إطفاء
    POLICE = 2.0           # سيارة شرطة
    VIP = 1.5              # موكب رسمي


class SignalPhase(Enum):
    """مراحل الإشارة الضوئية"""
    RED = "🔴"             # أحمر
    YELLOW = "🟡"          # أصفر
    GREEN = "🟢"           # أخضر


@dataclass
class TrafficLightPhase:
    """تعريف مرحلة الإشارة"""
    phase_id: int
    direction: str          # N, S, E, W
    duration: float         # المدة الأساسية (ثانية)
    min_duration: float     # الحد الأدنى
    max_duration: float     # الحد الأقصى
    lanes: List[str]        # الحارات المتحكم بها


@dataclass
class TrafficSignal:
    """تعريف إشارة ضوئية كاملة"""
    signal_id: str          # معرف الإشارة (B1, B2, إلخ)
    latitude: float         # الإحداثيات الجغرافية
    longitude: float
    phases: List[TrafficLightPhase]
    current_phase: int      # رقم المرحلة الحالية
    cycle_time: float       # مدة الدورة الكاملة
    vehicle_count: int      # عدد المركبات الحالي
    average_speed: float    # متوسط السرعة
    capacity: int           # السعة القصوى


@dataclass
class EmergencyVehicle:
    """تعريف سيارة طوارئ"""
    vehicle_id: str
    vehicle_type: VehicleType
    current_lane: str
    current_speed: float
    destination: str
    distance_to_destination: float
    detected_at: float      # المسافة التي تم الكشف عنها
    priority_level: int     # مستوى الأولوية (1-5)


class IntelligentTrafficSignalController:
    """
    متحكم الإشارات الضوئية الذكي
    يدير جميع الإشارات في المدينة
    """
    
    def __init__(self):
        """تهيئة النظام"""
        self.signals: Dict[str, TrafficSignal] = {}
        self.emergency_vehicles: Dict[str, EmergencyVehicle] = {}
        self.congestion_threshold = 0.7
        self.lookahead_distance = 150.0  # متر
        self.cycle_history = []
        self.performance_metrics = {
            'total_vehicles_processed': 0,
            'emergency_response_time': [],
            'average_delay': 0,
            'congestion_reduction': 0
        }
        self._initialize_signals()
    
    def _initialize_signals(self):
        """تهيئة الإشارات الضوئية في المدينة"""
        
        # تقاطع B1 - Stephansplatz
        self.signals['B1'] = TrafficSignal(
            signal_id='B1',
            latitude=48.2081,
            longitude=16.3738,
            phases=[
                TrafficLightPhase(0, 'North', 30, 20, 45, ['top1B1_0', 'top1B1_1']),
                TrafficLightPhase(1, 'East-West', 35, 25, 50, ['A1B1_0', 'A1B1_1']),
                TrafficLightPhase(2, 'South', 25, 15, 40, ['B1B2_0']),
            ],
            current_phase=0,
            cycle_time=90,
            vehicle_count=100,
            average_speed=25.0,
            capacity=150
        )
        
        # تقاطع B2 - Graben
        self.signals['B2'] = TrafficSignal(
            signal_id='B2',
            latitude=48.2095,
            longitude=16.3710,
            phases=[
                TrafficLightPhase(0, 'North-South', 35, 25, 50, ['B1B2_0', 'B2B3_0']),
                TrafficLightPhase(1, 'East-West', 30, 20, 45, ['A2B2_0']),
            ],
            current_phase=0,
            cycle_time=65,
            vehicle_count=80,
            average_speed=30.0,
            capacity=120
        )
        
        # تقاطع B3 - Hofburg
        self.signals['B3'] = TrafficSignal(
            signal_id='B3',
            latitude=48.2070,
            longitude=16.3630,
            phases=[
                TrafficLightPhase(0, 'North', 25, 15, 40, ['B2B3_0']),
                TrafficLightPhase(1, 'East-West', 30, 20, 45, ['A3B3_0']),
                TrafficLightPhase(2, 'South', 28, 18, 42, ['B3B4_0']),
            ],
            current_phase=0,
            cycle_time=83,
            vehicle_count=95,
            average_speed=28.0,
            capacity=100
        )
        
        # تقاطع B4 - Ringstrasse
        self.signals['B4'] = TrafficSignal(
            signal_id='B4',
            latitude=48.2100,
            longitude=16.3800,
            phases=[
                TrafficLightPhase(0, 'North-South', 40, 30, 55, ['B3B4_0']),
                TrafficLightPhase(1, 'East-West', 32, 22, 48, ['A4B4_0']),
            ],
            current_phase=0,
            cycle_time=72,
            vehicle_count=120,
            average_speed=35.0,
            capacity=180
        )
    
    def detect_emergency_vehicle(self, lane_id: str, vehicle: dict) -> bool:
        """
        🚑 كشف سيارة طوارئ في حارة معينة
        
        Args:
            lane_id: معرف الحارة
            vehicle: بيانات المركبة
        
        Returns:
            هل تم اكتشاف سيارة طوارئ؟
        """
        
        vehicle_type = vehicle.get('type', 'normal')
        if vehicle_type not in ['ambulance', 'fire_truck', 'police']:
            return False
        
        # تعريف سيارة الطوارئ
        type_map = {
            'ambulance': VehicleType.AMBULANCE,
            'fire_truck': VehicleType.FIRE_TRUCK,
            'police': VehicleType.POLICE
        }
        
        emergency = EmergencyVehicle(
            vehicle_id=vehicle.get('id', 'emergency_' + str(len(self.emergency_vehicles))),
            vehicle_type=type_map[vehicle_type],
            current_lane=lane_id,
            current_speed=vehicle.get('speed', 0),
            destination=vehicle.get('destination', 'Unknown'),
            distance_to_destination=vehicle.get('distance_to_destination', 1000),
            detected_at=self.lookahead_distance,
            priority_level=4 if vehicle_type == 'ambulance' else 3
        )
        
        self.emergency_vehicles[emergency.vehicle_id] = emergency
        
        print(f"🚑 تم اكتشاف سيارة طوارئ: {emergency.vehicle_id}")
        print(f"   النوع: {vehicle_type}")
        print(f"   الحارة: {lane_id}")
        print(f"   المسافة إلى الوجهة: {emergency.distance_to_destination:.1f} متر")
        
        return True
    
    def calculate_congestion_level(self, signal_id: str) -> float:
        """
        📊 حساب مستوى الازدحام في تقاطع معين
        
        Args:
            signal_id: معرف الإشارة
        
        Returns:
            مستوى الازدحام (0-1)
        """
        
        if signal_id not in self.signals:
            return 0
        
        signal = self.signals[signal_id]
        
        # 1️⃣ نسبة المركبات (60%)
        capacity_ratio = min(signal.vehicle_count / signal.capacity, 1.0)
        vehicle_contribution = capacity_ratio * 0.6
        
        # 2️⃣ تأثير السرعة (40%)
        expected_speed = 40  # كم/س
        speed_ratio = signal.average_speed / expected_speed if expected_speed > 0 else 1.0
        speed_contribution = (1 - speed_ratio) * 0.4
        
        # 3️⃣ الازدحام النهائي
        congestion = vehicle_contribution + speed_contribution
        
        return min(congestion, 1.0)
    
    def calculate_optimal_phase_duration(self, signal_id: str, phase_id: int) -> float:
        """
        ⏱️ حساب المدة المثلى لمرحلة معينة
        
        الفكرة: مدة أطول للاتجاهات التي فيها ازدحام أكثر
        
        Args:
            signal_id: معرف الإشارة
            phase_id: رقم المرحلة
        
        Returns:
            المدة المثلى (ثانية)
        """
        
        if signal_id not in self.signals:
            return 30
        
        signal = self.signals[signal_id]
        phase = signal.phases[phase_id]
        
        # احسب الازدحام
        congestion = self.calculate_congestion_level(signal_id)
        
        # حساب النسبة
        proportion = congestion
        
        # المعادلة
        optimal_duration = (
            phase.min_duration + 
            (proportion * (phase.max_duration - phase.min_duration))
        )
        
        # قيد إضافي: في حالة الطوارئ، قلل المدة للاتجاهات الأخرى
        if self.emergency_vehicles:
            optimal_duration = optimal_duration * 0.8
        
        return optimal_duration
    
    def get_next_priority_phase(self, signal_id: str) -> Tuple[int, str]:
        """
        🎯 تحديد المرحلة التالية ذات الأولوية
        
        الأولويات:
        1. سيارات الطوارئ
        2. الاتجاهات ذات الازدحام الأعلى
        3. الدورة الطبيعية
        
        Args:
            signal_id: معرف الإشارة
        
        Returns:
            (رقم المرحلة، السبب)
        """
        
        signal = self.signals[signal_id]
        
        # ✅ الأولوية 1: البحث عن سيارات طوارئ قريبة
        for emergency_id, emergency in self.emergency_vehicles.items():
            # تحقق من الحارات في هذا التقاطع
            for phase in signal.phases:
                if emergency.current_lane in phase.lanes:
                    return (phase.phase_id, f"🚑 أولوية طوارئ - {emergency_id}")
        
        # ✅ الأولوية 2: الاتجاه ذو أعلى ازدحام
        max_congestion = -1
        best_phase = signal.current_phase
        
        for phase in signal.phases:
            # احسب الازدحام للاتجاه هذا
            # (في التطبيق الحقيقي، ستكون هناك مستشعرات لكل حارة)
            congestion = self.calculate_congestion_level(signal_id)
            
            if congestion > max_congestion:
                max_congestion = congestion
                best_phase = phase.phase_id
        
        if max_congestion > self.congestion_threshold:
            return (best_phase, f"⚠️ ازدحام عالي - {max_congestion:.1%}")
        
        # ✅ الأولوية 3: الدورة الطبيعية
        next_phase = (signal.current_phase + 1) % len(signal.phases)
        return (next_phase, "➡️ دورة طبيعية")
    
    def green_wave_coordination(self, route: List[str]) -> Dict[str, float]:
        """
        🌊 تنسيق الموجة الخضراء (Green Wave)
        
        جعل الإشارات الخضراء تتزامن على المسار
        بحيث لا تضطر المركبات للتوقف
        
        Args:
            route: قائمة معرفات التقاطعات بالترتيب (B1 -> B2 -> B3 -> B4)
        
        Returns:
            قاموس بأوقات الإزاحة (offset) لكل تقاطع
        """
        
        offsets = {}
        
        if not route or route[0] not in self.signals:
            return offsets
        
        # الحساب: المسافة / السرعة المتوقعة
        cumulative_time = 0
        
        for i, signal_id in enumerate(route):
            if signal_id not in self.signals:
                continue
            
            if i > 0:
                # احسب المسافة بين التقاطعات السابقة
                prev_signal_id = route[i-1]
                distance = self._calculate_distance(prev_signal_id, signal_id)
                expected_speed = 40  # كم/س = 11.1 م/ث
                travel_time = distance / (expected_speed * 1000 / 3600)
                cumulative_time += travel_time
            
            # ضع الإزاحة
            offsets[signal_id] = cumulative_time % self.signals[signal_id].cycle_time
        
        return offsets
    
    def _calculate_distance(self, signal_id1: str, signal_id2: str) -> float:
        """حساب المسافة بين تقاطعين (متر)"""
        
        if signal_id1 not in self.signals or signal_id2 not in self.signals:
            return 0
        
        s1 = self.signals[signal_id1]
        s2 = self.signals[signal_id2]
        
        # Haversine formula (مبسطة)
        lat_diff = (s2.latitude - s1.latitude) * 111000
        lon_diff = (s2.longitude - s1.longitude) * 111000 * 0.76
        
        distance = (lat_diff**2 + lon_diff**2)**0.5
        return distance
    
    def update_signal_phase(self, signal_id: str, new_phase: int):
        """
        🔄 تحديث مرحلة الإشارة
        
        Args:
            signal_id: معرف الإشارة
            new_phase: رقم المرحلة الجديدة
        """
        
        if signal_id not in self.signals:
            return
        
        signal = self.signals[signal_id]
        old_phase = signal.current_phase
        signal.current_phase = new_phase
        
        # احسب المدة الجديدة
        duration = self.calculate_optimal_phase_duration(signal_id, new_phase)
        signal.phases[new_phase].duration = duration
        
        print(f"🔄 تحديث الإشارة {signal_id}:")
        print(f"   من مرحلة {old_phase} ({signal.phases[old_phase].direction})")
        print(f"   إلى مرحلة {new_phase} ({signal.phases[new_phase].direction})")
        print(f"   المدة الجديدة: {duration:.1f} ثانية")
    
    def manage_emergency_route(self, emergency_id: str) -> List[Tuple[str, float]]:
        """
        🚨 إدارة مسار سيارة الطوارئ
        
        تحديد أفضل مسار وضبط جميع الإشارات على المسار
        
        Args:
            emergency_id: معرف سيارة الطوارئ
        
        Returns:
            قائمة بـ (معرف التقاطع، مدة الإشارة الخضراء)
        """
        
        if emergency_id not in self.emergency_vehicles:
            return []
        
        emergency = self.emergency_vehicles[emergency_id]
        
        # استدعاء خوارزمية Dijkstra لإيجاد أقصر مسار
        best_route = self._find_optimal_route(emergency.current_lane, emergency.destination)
        
        # اضبط جميع الإشارات على المسار
        adjustments = []
        
        for signal_id in best_route:
            if signal_id not in self.signals:
                continue
            
            signal = self.signals[signal_id]
            
            # اجعل الإشارة خضراء للمسار الذي تسلكه سيارة الطوارئ
            next_phase, reason = self.get_next_priority_phase(signal_id)
            
            # وقت انتظار أقل
            green_time = 25  # ثانية (وقت قصير)
            
            self.update_signal_phase(signal_id, next_phase)
            adjustments.append((signal_id, green_time))
            
            print(f"🚦 {signal_id}: {reason}")
        
        return adjustments
    
    def _find_optimal_route(self, start: str, destination: str) -> List[str]:
        """
        🛣️ العثور على أفضل مسار باستخدام Dijkstra
        (تطبيق مبسط)
        """
        
        # تعريف الرسم البياني للشبكة
        network = {
            'B1': {'distance': 0, 'neighbors': ['B2', 'B3']},
            'B2': {'distance': 500, 'neighbors': ['B1', 'B3', 'B4']},
            'B3': {'distance': 600, 'neighbors': ['B1', 'B2', 'B4']},
            'B4': {'distance': 800, 'neighbors': ['B2', 'B3']},
        }
        
        # Dijkstra algorithm
        visited = set()
        distances = {signal_id: float('inf') for signal_id in network}
        distances['B1'] = 0
        parents = {}
        
        while visited != set(network.keys()):
            current = min(
                (node for node in network if node not in visited),
                key=lambda x: distances[x],
                default=None
            )
            
            if current is None:
                break
            
            visited.add(current)
            
            for neighbor in network[current]['neighbors']:
                if neighbor in visited:
                    continue
                
                new_distance = distances[current] + network[current]['distance']
                
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    parents[neighbor] = current
        
        # بناء المسار
        path = []
        current = 'B4'
        
        while current in parents:
            path.insert(0, current)
            current = parents[current]
        
        path.insert(0, current)
        return path[:4]  # أقصى 4 تقاطعات
    
    def get_system_status(self) -> Dict:
        """📊 الحصول على حالة النظام الكاملة"""
        
        signals_status = {}
        total_congestion = 0
        total_vehicles = 0
        
        for signal_id, signal in self.signals.items():
            congestion = self.calculate_congestion_level(signal_id)
            total_congestion += congestion
            total_vehicles += signal.vehicle_count
            
            # تصنيف
            if congestion > 0.85:
                status = "🔴 حرج / CRITICAL"
            elif congestion > 0.75:
                status = "🔴 شديد / HIGH"
            elif congestion > 0.60:
                status = "🟠 متوسط / MEDIUM"
            elif congestion > 0.40:
                status = "🟡 خفيف / LIGHT"
            else:
                status = "🟢 سيال / FREE"
            
            signals_status[signal_id] = {
                'congestion': f"{congestion:.1%}",
                'status': status,
                'vehicles': signal.vehicle_count,
                'capacity': signal.capacity,
                'speed': f"{signal.average_speed:.1f} km/h",
                'current_phase': signal.current_phase,
                'emergency_active': any(
                    e.current_lane in [lane for phase in signal.phases for lane in phase.lanes]
                    for e in self.emergency_vehicles.values()
                )
            }
        
        avg_congestion = total_congestion / len(self.signals) if self.signals else 0
        
        return {
            'timestamp': datetime.now().isoformat(),
            'signals': signals_status,
            'total_vehicles': total_vehicles,
            'average_congestion': f"{avg_congestion:.1%}",
            'emergency_vehicles_active': len(self.emergency_vehicles),
            'system_health': self._calculate_system_health(avg_congestion),
            'recommendations': self._generate_recommendations()
        }
    
    def _calculate_system_health(self, avg_congestion: float) -> Dict:
        """حساب صحة النظام"""
        
        if avg_congestion > 0.85:
            health = "🔴 حرج"
            efficiency = 100 - (avg_congestion * 100)
        elif avg_congestion > 0.75:
            health = "🔴 سيء"
            efficiency = 100 - (avg_congestion * 100)
        elif avg_congestion > 0.60:
            health = "🟠 متوسط"
            efficiency = 100 - (avg_congestion * 100)
        elif avg_congestion > 0.40:
            health = "🟡 جيد"
            efficiency = 100 - (avg_congestion * 100)
        else:
            health = "🟢 ممتاز"
            efficiency = 100 - (avg_congestion * 100)
        
        return {
            'status': health,
            'efficiency': f"{efficiency:.1f}%"
        }
    
    def _generate_recommendations(self) -> List[str]:
        """توليد التوصيات"""
        
        recommendations = []
        
        # تحليل كل تقاطع
        for signal_id, signal in self.signals.items():
            congestion = self.calculate_congestion_level(signal_id)
            
            if congestion > 0.85:
                recommendations.append(f"🚨 {signal_id}: إجلاء فوري - وجه كل المركبات للطرق البديلة")
            elif congestion > 0.75:
                recommendations.append(f"⚠️ {signal_id}: ازدحام شديد - زد مدة الإشارة الخضراء")
            elif congestion > 0.60:
                recommendations.append(f"📍 {signal_id}: ازدحام متوسط - اقترح مسارات بديلة")
        
        # توصيات سيارات الطوارئ
        if self.emergency_vehicles:
            recommendations.append(f"🚑 {len(self.emergency_vehicles)} سيارة طوارئ نشطة - أعط الأولوية!")
        
        return recommendations if recommendations else ["✅ النظام يعمل بكفاءة عالية"]


# ============================================================================
# مثال على الاستخدام
# ============================================================================

def main():
    """
    مثال عملي على استخدام النظام
    """
    
    print("=" * 70)
    print("🚦 نظام إدارة الإشارات الضوئية الذكي الشامل")
    print("Intelligent Traffic Signal Management System")
    print("=" * 70)
    print()
    
    # إنشاء النظام
    system = IntelligentTrafficSignalController()
    
    # السيناريو: صباح الذروة مع حادث
    print("📍 السيناريو: صباح الذروة (08:15) مع كشف سيارة إسعاف")
    print("-" * 70)
    print()
    
    # حدّث بيانات المركبات
    system.signals['B1'].vehicle_count = 140
    system.signals['B1'].average_speed = 15
    system.signals['B2'].vehicle_count = 100
    system.signals['B2'].average_speed = 20
    system.signals['B3'].vehicle_count = 110
    system.signals['B3'].average_speed = 22
    system.signals['B4'].vehicle_count = 150
    system.signals['B4'].average_speed = 12
    
    # اكتشاف سيارة إسعاف
    print("🚑 اكتشاف سيارة إسعاف:")
    print("-" * 70)
    system.detect_emergency_vehicle('A1B1_0', {
        'id': 'ambulance_001',
        'type': 'ambulance',
        'speed': 60,
        'destination': 'Hospital',
        'distance_to_destination': 2500
    })
    print()
    
    # عرض حالة النظام قبل الإجراء
    print("📊 حالة النظام الحالية:")
    print("-" * 70)
    status = system.get_system_status()
    
    print(f"\n⏰ الوقت: {status['timestamp']}")
    print(f"🚗 إجمالي المركبات: {status['total_vehicles']}")
    print(f"📈 متوسط الازدحام: {status['average_congestion']}")
    print(f"\n🏥 صحة النظام:")
    print(f"   الحالة: {status['system_health']['status']}")
    print(f"   الكفاءة: {status['system_health']['efficiency']}")
    
    print(f"\n🚦 حالة التقاطعات:")
    for signal_id, signal_status in status['signals'].items():
        print(f"\n   {signal_id} - {signal_status['status']}")
        print(f"      المركبات: {signal_status['vehicles']}/{signal_status['capacity']}")
        print(f"      الازدحام: {signal_status['congestion']}")
        print(f"      السرعة: {signal_status['speed']}")
        if signal_status['emergency_active']:
            print(f"      🚑 سيارة طوارئ نشطة!")
    
    # إدارة مسار سيارة الطوارئ
    print("\n\n🚨 إدارة مسار سيارة الطوارئ:")
    print("-" * 70)
    
    adjustments = system.manage_emergency_route('ambulance_001')
    
    print(f"\n✅ تم تعديل {len(adjustments)} تقاطع على المسار")
    
    # تنسيق الموجة الخضراء على المسار
    print("\n\n🌊 تنسيق الموجة الخضراء (Green Wave):")
    print("-" * 70)
    
    route = ['B1', 'B2', 'B3', 'B4']
    offsets = system.green_wave_coordination(route)
    
    print(f"\nمسار سيارة الإسعاف: {' → '.join(route)}")
    print("\nأوقات الإزاحة (Offsets) لكل تقاطع:")
    for signal_id, offset in offsets.items():
        print(f"   {signal_id}: {offset:.2f} ثانية")
    
    # التوصيات النهائية
    print("\n\n💡 التوصيات:")
    print("-" * 70)
    
    for i, rec in enumerate(status['recommendations'], 1):
        print(f"{i}. {rec}")
    
    # حساب وقت الاستجابة
    print("\n\n⏱️ معايير الأداء:")
    print("-" * 70)
    
    ambulance = system.emergency_vehicles['ambulance_001']
    estimated_time = ambulance.distance_to_destination / 50  # 50 كم/س متوسط
    print(f"\n📍 سيارة الإسعاف:")
    print(f"   المسافة إلى الهدف: {ambulance.distance_to_destination:.0f} متر")
    print(f"   الوقت المتوقع: {estimated_time:.1f} دقيقة")
    print(f"   أولوية: {ambulance.priority_level}/5")
    
    print("\n" + "=" * 70)
    print("✅ انتهت عملية المحاكاة")
    print("=" * 70)


if __name__ == '__main__':
    main()
