"""
Smart Traffic System - Advanced Traffic Management
نظام المرور الذكي - إدارة المرور المتقدمة

كشف الازدحام + توجيه ديناميكي + تحكم ذكي في الإشارات
"""

import time
import json
from datetime import datetime
from typing import Dict, List, Tuple
import math

class TrafficCongestionDetector:
    """كاشف الازدحام الذكي - Smart Congestion Detector"""
    
    def __init__(self):
        self.intersections = {
            'B1': {'name': 'Stephansplatz', 'vehicle_capacity': 150, 'lanes': 4},
            'B2': {'name': 'Graben', 'vehicle_capacity': 120, 'lanes': 3},
            'B3': {'name': 'Hofburg', 'vehicle_capacity': 100, 'lanes': 2},
            'B4': {'name': 'Ringstrasse', 'vehicle_capacity': 180, 'lanes': 4}
        }
        self.congestion_threshold = 0.7  # 70% = ازدحام
        self.expected_speeds = {  # كم/س
            'B1': 40,
            'B2': 35,
            'B3': 30,
            'B4': 45
        }
        self.congestion_history = {}
    
    def calculate_congestion_level(self, intersection_id: str, 
                                   vehicle_count: int, 
                                   average_speed: float) -> float:
        """
        حساب مستوى الازدحام من 0 (سيال) إلى 1 (مختنق)
        Calculate congestion level from 0 (free) to 1 (gridlock)
        """
        if intersection_id not in self.intersections:
            return 0
        
        capacity = self.intersections[intersection_id]['vehicle_capacity']
        expected_speed = self.expected_speeds.get(intersection_id, 40)
        
        # نسبة المركبات من السعة
        capacity_ratio = min(vehicle_count / capacity, 1.0)
        
        # نسبة السرعة المتوقعة
        if expected_speed > 0:
            speed_ratio = average_speed / expected_speed
        else:
            speed_ratio = 1.0
        
        # الازدحام = (نسبة المركبات) + (1 - نسبة السرعة)
        congestion = (capacity_ratio * 0.6) + ((1 - speed_ratio) * 0.4)
        return min(congestion, 1.0)
    
    def detect_bottlenecks(self, traffic_data: Dict) -> List[Dict]:
        """
        تحديد نقاط الاختناق
        Identify traffic bottlenecks
        """
        bottlenecks = []
        
        for intersection_id, data in traffic_data.items():
            if intersection_id not in self.intersections:
                continue
            
            vehicle_count = data.get('vehicle_count', 0)
            avg_speed = data.get('average_speed', 0)
            
            congestion = self.calculate_congestion_level(
                intersection_id, vehicle_count, avg_speed
            )
            
            if congestion > self.congestion_threshold:
                severity = 'critical' if congestion > 0.85 else 'high' if congestion > 0.75 else 'medium'
                
                bottlenecks.append({
                    'intersection_id': intersection_id,
                    'name': self.intersections[intersection_id]['name'],
                    'congestion_level': congestion,
                    'severity': severity,
                    'vehicle_count': vehicle_count,
                    'capacity': self.intersections[intersection_id]['vehicle_capacity'],
                    'average_speed': avg_speed,
                    'expected_speed': self.expected_speeds[intersection_id],
                    'timestamp': datetime.now().isoformat()
                })
        
        # ترتيب حسب الخطورة
        return sorted(bottlenecks, key=lambda x: x['congestion_level'], reverse=True)
    
    def predict_congestion_trend(self, intersection_id: str, 
                                 historical_data: List[float]) -> Dict:
        """
        التنبؤ باتجاه الازدحام
        Predict congestion trend
        """
        if len(historical_data) < 2:
            return {'trend': 'stable', 'direction': 0}
        
        # حساب الاتجاه (خط اتجاه بسيط)
        recent = historical_data[-5:] if len(historical_data) >= 5 else historical_data
        
        if len(recent) < 2:
            return {'trend': 'stable', 'direction': 0}
        
        # معدل التغيير
        change_rate = (recent[-1] - recent[0]) / len(recent)
        
        if change_rate > 0.05:
            trend = 'increasing'  # يزداد
        elif change_rate < -0.05:
            trend = 'decreasing'  # يتناقص
        else:
            trend = 'stable'  # مستقر
        
        return {
            'trend': trend,
            'direction': change_rate,
            'prediction': recent[-1] + (change_rate * 5)  # التنبؤ بـ 5 دقائق
        }
    
    def get_congestion_map(self, traffic_data: Dict) -> Dict:
        """
        إنشاء خريطة ازدحام المدينة
        Create city congestion map
        """
        congestion_map = {}
        
        for intersection_id in self.intersections:
            if intersection_id in traffic_data:
                data = traffic_data[intersection_id]
                vehicle_count = data.get('vehicle_count', 0)
                avg_speed = data.get('average_speed', 0)
                
                congestion = self.calculate_congestion_level(
                    intersection_id, vehicle_count, avg_speed
                )
                
                # تحديد اللون
                if congestion > 0.8:
                    color = '🔴'  # أحمر - ازدحام شديد
                elif congestion > 0.6:
                    color = '🟠'  # برتقالي - ازدحام متوسط
                elif congestion > 0.4:
                    color = '🟡'  # أصفر - ازدحام خفيف
                else:
                    color = '🟢'  # أخضر - سيال
                
                congestion_map[intersection_id] = {
                    'name': self.intersections[intersection_id]['name'],
                    'congestion_level': congestion,
                    'color': color,
                    'vehicle_count': vehicle_count,
                    'status': self._get_status_text(congestion)
                }
        
        return congestion_map
    
    def _get_status_text(self, congestion: float) -> str:
        """نص الحالة"""
        if congestion > 0.85:
            return 'ازدحام شديد جداً / Gridlock'
        elif congestion > 0.75:
            return 'ازدحام شديد / Heavy'
        elif congestion > 0.6:
            return 'ازدحام متوسط / Moderate'
        elif congestion > 0.4:
            return 'ازدحام خفيف / Light'
        else:
            return 'حركة سيالة / Free Flow'


class DynamicRouteOptimizer:
    """محسّن المسارات الديناميكي - Dynamic Route Optimizer"""
    
    def __init__(self):
        self.city_graph = {
            'B1': {'adjacent': ['B2', 'B3'], 'distance': {'B2': 1.2, 'B3': 0.8}},
            'B2': {'adjacent': ['B1', 'B3', 'B4'], 'distance': {'B1': 1.2, 'B3': 0.9, 'B4': 1.1}},
            'B3': {'adjacent': ['B1', 'B2', 'B4'], 'distance': {'B1': 0.8, 'B2': 0.9, 'B4': 1.3}},
            'B4': {'adjacent': ['B2', 'B3'], 'distance': {'B2': 1.1, 'B3': 1.3}}
        }
        self.congestion_detector = TrafficCongestionDetector()
    
    def calculate_route_cost(self, route: List[str], 
                            congestion_data: Dict[str, float]) -> float:
        """
        حساب تكلفة المسار (وقت السفر المتوقع)
        Calculate route cost (expected travel time)
        """
        total_cost = 0
        
        for i in range(len(route) - 1):
            current = route[i]
            next_node = route[i + 1]
            
            # المسافة الأساسية (كم)
            if current in self.city_graph and next_node in self.city_graph[current]['distance']:
                distance = self.city_graph[current]['distance'][next_node]
            else:
                distance = 1.0
            
            # الازدحام على هذا الطريق
            congestion = congestion_data.get(current, 0.5)
            
            # السرعة المتأثرة بالازدحام (كم/س)
            base_speed = 40  # السرعة الأساسية
            affected_speed = base_speed * (1 - congestion)
            
            # الوقت = المسافة / السرعة
            time_minutes = (distance / affected_speed) * 60
            
            total_cost += time_minutes
        
        return total_cost
    
    def find_optimal_route(self, start: str, destination: str, 
                          congestion_data: Dict[str, float]) -> Dict:
        """
        إيجاد أفضل مسار بناءً على الازدحام الحالي
        Find optimal route based on current congestion
        """
        # مسارات ممكنة (تبسيط - في الواقع نستخدم Dijkstra)
        possible_routes = [
            [start, destination],  # مباشر
            [start, 'B2', destination],  # عبر B2
            [start, 'B3', destination],  # عبر B3
        ]
        
        # حساب التكلفة لكل مسار
        routes_with_costs = []
        for route in possible_routes:
            if all(node in self.city_graph for node in route):
                cost = self.calculate_route_cost(route, congestion_data)
                routes_with_costs.append({
                    'route': route,
                    'travel_time_minutes': cost,
                    'distance_km': sum(
                        self.city_graph[route[i]]['distance'].get(route[i+1], 1.0)
                        for i in range(len(route)-1)
                    )
                })
        
        # أفضل مسار
        optimal = min(routes_with_costs, key=lambda x: x['travel_time_minutes'])
        
        return {
            'route': optimal['route'],
            'travel_time_minutes': optimal['travel_time_minutes'],
            'distance_km': optimal['distance_km'],
            'alternatives': sorted(routes_with_costs, 
                                  key=lambda x: x['travel_time_minutes'])[:2]
        }


class AdaptiveTrafficLightControl:
    """تحكم ديناميكي في الإشارات المرورية"""
    
    def __init__(self):
        self.intersections = {
            'B1': {'min_duration': 15, 'max_duration': 60, 'current_duration': 30},
            'B2': {'min_duration': 15, 'max_duration': 50, 'current_duration': 25},
            'B3': {'min_duration': 10, 'max_duration': 45, 'current_duration': 20},
            'B4': {'min_duration': 15, 'max_duration': 65, 'current_duration': 35}
        }
    
    def calculate_optimal_duration(self, intersection_id: str,
                                   vehicle_queue: int,
                                   total_vehicles: int) -> int:
        """
        حساب مدة المرحلة الأمثل بناءً على طلب المركبات
        Calculate optimal phase duration based on vehicle demand
        """
        if total_vehicles == 0:
            return self.intersections[intersection_id]['min_duration']
        
        config = self.intersections[intersection_id]
        proportion = vehicle_queue / total_vehicles
        
        # مدة ديناميكية
        duration = (config['min_duration'] + 
                   (proportion * (config['max_duration'] - config['min_duration'])))
        
        return int(duration)
    
    def coordinate_intersections(self, intersections_data: Dict) -> Dict:
        """
        تنسيق الإشارات بين التقاطعات (موجة خضراء)
        Coordinate traffic lights (green wave)
        """
        coordinated = {}
        
        # حساب التأخير لإنشاء موجة خضراء
        for intersection_id, data in intersections_data.items():
            vehicle_queue = data.get('queue_length', 0)
            total_vehicles = sum(d.get('queue_length', 0) 
                               for d in intersections_data.values())
            
            duration = self.calculate_optimal_duration(
                intersection_id, vehicle_queue, total_vehicles
            )
            
            coordinated[intersection_id] = {
                'phase_duration': duration,
                'green_wave_offset': self._calculate_offset(intersection_id)
            }
        
        return coordinated
    
    def _calculate_offset(self, intersection_id: str) -> float:
        """حساب تأخير الموجة الخضراء"""
        # تبسيط - في الواقع نحسبها بناءً على المسافة والسرعة
        offsets = {'B1': 0, 'B2': 15, 'B3': 25, 'B4': 35}
        return offsets.get(intersection_id, 0)


class SmartTrafficSystem:
    """النظام المتكامل للمرور الذكي"""
    
    def __init__(self):
        self.congestion_detector = TrafficCongestionDetector()
        self.route_optimizer = DynamicRouteOptimizer()
        self.traffic_light_control = AdaptiveTrafficLightControl()
    
    def get_system_status(self, traffic_data: Dict) -> Dict:
        """الحصول على حالة النظام الشاملة"""
        
        bottlenecks = self.congestion_detector.detect_bottlenecks(traffic_data)
        congestion_map = self.congestion_detector.get_congestion_map(traffic_data)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'congestion_map': congestion_map,
            'bottlenecks': bottlenecks,
            'system_health': self._calculate_system_health(congestion_map),
            'recommendations': self._get_recommendations(bottlenecks)
        }
    
    def _calculate_system_health(self, congestion_map: Dict) -> Dict:
        """حساب صحة النظام العامة"""
        if not congestion_map:
            return {'overall': 'normal', 'percentage': 100}
        
        avg_congestion = sum(d['congestion_level'] for d in congestion_map.values()) / len(congestion_map)
        
        if avg_congestion > 0.75:
            status = 'critical'
            percentage = int((1 - avg_congestion) * 100)
        elif avg_congestion > 0.6:
            status = 'warning'
            percentage = int((1 - avg_congestion) * 100)
        else:
            status = 'normal'
            percentage = int((1 - avg_congestion) * 100)
        
        return {'status': status, 'avg_congestion': avg_congestion, 'efficiency': percentage}
    
    def _get_recommendations(self, bottlenecks: List[Dict]) -> List[str]:
        """الحصول على توصيات لتحسين المرور"""
        recommendations = []
        
        if not bottlenecks:
            recommendations.append('✅ حركة مرور سيالة / Normal traffic flow')
        else:
            for bottleneck in bottlenecks[:2]:
                intersection = bottleneck['name']
                severity = bottleneck['severity']
                
                if severity == 'critical':
                    recommendations.append(
                        f"🚨 توجيه المرور بعيداً عن {intersection} / Divert traffic from {intersection}"
                    )
                else:
                    recommendations.append(
                        f"⚠️ زيادة مدة الإشارة الخضراء في {intersection} / Increase green time at {intersection}"
                    )
        
        return recommendations


# مثال على الاستخدام
if __name__ == "__main__":
    # إنشاء بيانات مرور تجريبية
    traffic_data = {
        'B1': {'vehicle_count': 120, 'average_speed': 20},
        'B2': {'vehicle_count': 95, 'average_speed': 25},
        'B3': {'vehicle_count': 65, 'average_speed': 22},
        'B4': {'vehicle_count': 150, 'average_speed': 15}
    }
    
    # تشغيل النظام
    system = SmartTrafficSystem()
    status = system.get_system_status(traffic_data)
    
    print("\n" + "="*70)
    print("🚦 SMART TRAFFIC SYSTEM STATUS")
    print("="*70)
    
    # عرض خريطة الازدحام
    print("\n🗺️  CONGESTION MAP:")
    for intersection_id, data in status['congestion_map'].items():
        print(f"  {data['color']} {data['name']}: {data['status']}")
    
    # عرض نقاط الاختناق
    if status['bottlenecks']:
        print("\n🔴 BOTTLENECKS DETECTED:")
        for bn in status['bottlenecks']:
            print(f"  • {bn['name']}: {bn['severity'].upper()} ({bn['congestion_level']:.0%})")
    
    # عرض الحالة الصحية
    health = status['system_health']
    print(f"\n📊 SYSTEM HEALTH: {health['status'].upper()} ({health['efficiency']}% efficiency)")
    
    # عرض التوصيات
    print("\n💡 RECOMMENDATIONS:")
    for rec in status['recommendations']:
        print(f"  {rec}")
    
    print("\n" + "="*70)
