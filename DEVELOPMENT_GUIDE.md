# 🚀 دليل التطوير والتخصيص السريع
# Quick Development & Customization Guide

## 🎯 البدء السريع (5 دقائق)

### 1. تشغيل النظام الأساسي
```bash
cd e:\Traffic
python INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py
```

### 2. تشغيل المحاكاة الكاملة
```bash
python TRAFFIC_SIMULATION.py
```

### 3. إضافة تقاطع جديد
```python
# في INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py - في دالة _initialize_signals()

self.signals['B5'] = TrafficSignal(
    signal_id='B5',
    latitude=48.2085,           # خط العرض
    longitude=16.3800,          # خط الطول
    phases=[
        TrafficLightPhase(
            phase_id=0,
            direction='North',
            duration=30,        # المدة الأساسية
            min_duration=20,    # الحد الأدنى
            max_duration=50,    # الحد الأقصى
            lanes=['A5B5_0', 'A5B5_1']  # الحارات
        ),
        TrafficLightPhase(
            phase_id=1,
            direction='East-West',
            duration=35,
            min_duration=25,
            max_duration=55,
            lanes=['B4B5_0']
        ),
    ],
    current_phase=0,
    cycle_time=85,              # مدة الدورة الكاملة
    vehicle_count=0,
    average_speed=35.0,
    capacity=160                # السعة القصوى
)
```

---

## 🔧 التخصيص المتقدم

### تغيير معاملات الازدحام
```python
# غيّر هذه القيم في __init__:

self.congestion_threshold = 0.7     # عتبة الازدحام (0-1)
self.lookahead_distance = 150.0     # مسافة الكشف المسبق (متر)

# أيضاً غيّر نسب المعادلة:
# الحالي: 60% للمركبات، 40% للسرعة
# يمكن تغييرها حسب احتياجاتك:

# في calculate_congestion_level:
vehicle_contribution = capacity_ratio * 0.7    # 70% للمركبات
speed_contribution = (1 - speed_ratio) * 0.3   # 30% للسرعة
```

### تغيير أولويات الطوارئ
```python
# في detect_emergency_vehicle():

type_map = {
    'ambulance': VehicleType.AMBULANCE,      # أولوية: 4/5
    'fire_truck': VehicleType.FIRE_TRUCK,    # أولوية: 4/5
    'police': VehicleType.POLICE,            # أولوية: 3/5
    'vip': VehicleType.VIP,                  # أولوية: 2/5
}

# غيّر priority_level:
emergency.priority_level = 5    # أعلى أولوية
```

### تعديل سرعات التقاطعات
```python
# في get_next_priority_phase():

# غيّر السرعة المتوقعة (الافتراضية 40 كم/س):
expected_speed = 40    # كم/س

# أو اجعلها مختلفة لكل تقاطع:
EXPECTED_SPEEDS = {
    'B1': 30,   # منطقة حضرية
    'B2': 35,   # منطقة مختلطة
    'B3': 40,   # طريق سريع
    'B4': 45,   # طريق خارج المدينة
}
```

---

## 📊 قراءة البيانات والنتائج

### الحصول على معلومات تقاطع
```python
system = IntelligentTrafficSignalController()

# الازدحام
congestion = system.calculate_congestion_level('B1')
print(f"الازدحام في B1: {congestion:.1%}")

# المرحلة التالية ذات الأولوية
next_phase, reason = system.get_next_priority_phase('B1')
print(f"المرحلة التالية: {next_phase}")
print(f"السبب: {reason}")

# المدة المثلى
duration = system.calculate_optimal_phase_duration('B1', 0)
print(f"المدة المثلى: {duration:.1f} ثانية")

# حالة النظام الكاملة
status = system.get_system_status()
print(json.dumps(status, indent=2, ensure_ascii=False))
```

### طباعة النتائج بصيغة مختلفة
```python
# CSV Format
import csv

def export_to_csv(system, filename):
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['Signal', 'Congestion', 'Vehicles', 'Speed', 'Phase'])
        
        for signal_id, signal in system.signals.items():
            congestion = system.calculate_congestion_level(signal_id)
            writer.writerow([
                signal_id,
                f"{congestion:.1%}",
                signal.vehicle_count,
                f"{signal.average_speed:.1f}",
                signal.current_phase
            ])

export_to_csv(system, 'traffic_report.csv')
```

---

## 🧪 الاختبار والتصحيح

### اختبار وحدة واحدة
```python
def test_single_intersection():
    system = IntelligentTrafficSignalController()
    
    # ضبط البيانات
    system.signals['B1'].vehicle_count = 140
    system.signals['B1'].average_speed = 15
    
    # اختبر الازدحام
    congestion = system.calculate_congestion_level('B1')
    assert 0.75 < congestion < 0.85, f"Expected high congestion, got {congestion}"
    
    # اختبر المرحلة التالية
    next_phase, _ = system.get_next_priority_phase('B1')
    assert next_phase in [0, 1, 2], f"Invalid phase: {next_phase}"
    
    print("✅ جميع الاختبارات نجحت!")

test_single_intersection()
```

### تتبع القيم
```python
def debug_congestion_calculation(signal_id, vehicle_count, avg_speed):
    system = IntelligentTrafficSignalController()
    
    signal = system.signals[signal_id]
    
    # المكون 1
    capacity_ratio = vehicle_count / signal.capacity
    vehicle_contribution = capacity_ratio * 0.6
    
    print(f"📊 تفصيل الازدحام لـ {signal_id}:")
    print(f"  السعة: {signal.capacity} مركبة")
    print(f"  المركبات الحالية: {vehicle_count}")
    print(f"  نسبة السعة: {capacity_ratio:.1%}")
    print(f"  مساهمة المركبات (60%): {vehicle_contribution:.2f}")
    
    # المكون 2
    expected_speed = 40
    speed_ratio = avg_speed / expected_speed
    speed_contribution = (1 - speed_ratio) * 0.4
    
    print(f"  السرعة المتوقعة: {expected_speed} كم/س")
    print(f"  السرعة الفعلية: {avg_speed} كم/س")
    print(f"  نسبة السرعة: {speed_ratio:.1%}")
    print(f"  مساهمة السرعة (40%): {speed_contribution:.2f}")
    
    # النتيجة
    total = vehicle_contribution + speed_contribution
    print(f"  📈 الازدحام النهائي: {total:.1%}")
    
    return total

debug_congestion_calculation('B1', 140, 15)
```

---

## 🌐 التكامل مع الأنظمة الأخرى

### التكامل مع API خارجي (GPS)
```python
import requests

def get_real_time_traffic():
    """الحصول على بيانات حقيقية من خدمة GPS"""
    
    try:
        # مثال: Google Maps API
        response = requests.get(
            'https://maps.googleapis.com/maps/api/traffic/v1',
            params={
                'key': 'YOUR_API_KEY',
                'region': 'AT',
                'traffic_model': 'best_guess'
            }
        )
        
        if response.status_code == 200:
            return response.json()
        
    except Exception as e:
        print(f"❌ خطأ: {e}")
    
    return None

def update_system_from_api(system):
    """تحديث النظام بالبيانات الحقيقية"""
    
    traffic_data = get_real_time_traffic()
    
    if traffic_data:
        # معالجة البيانات
        for intersection in traffic_data.get('intersections', []):
            signal_id = intersection.get('id')
            vehicle_count = intersection.get('vehicle_count', 0)
            avg_speed = intersection.get('average_speed', 30)
            
            if signal_id in system.signals:
                system.signals[signal_id].vehicle_count = vehicle_count
                system.signals[signal_id].average_speed = avg_speed
        
        return True
    
    return False
```

### التكامل مع قاعدة بيانات
```python
import sqlite3

def save_to_database(system, db_name='traffic.db'):
    """حفظ البيانات في قاعدة بيانات"""
    
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # إنشاء الجدول إن لم يكن موجوداً
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS traffic_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            signal_id TEXT,
            congestion_level REAL,
            vehicle_count INTEGER,
            average_speed REAL,
            current_phase INTEGER
        )
    ''')
    
    # إدراج البيانات
    for signal_id, signal in system.signals.items():
        congestion = system.calculate_congestion_level(signal_id)
        
        cursor.execute('''
            INSERT INTO traffic_data
            (signal_id, congestion_level, vehicle_count, average_speed, current_phase)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            signal_id,
            congestion,
            signal.vehicle_count,
            signal.average_speed,
            signal.current_phase
        ))
    
    conn.commit()
    conn.close()
    
    print("✅ تم حفظ البيانات في قاعدة البيانات")

# الاستخدام
system = IntelligentTrafficSignalController()
save_to_database(system)
```

---

## 📱 تطوير تطبيق موبايل

### REST API للنظام
```python
from flask import Flask, jsonify, request

app = Flask(__name__)
system = IntelligentTrafficSignalController()

@app.route('/api/status', methods=['GET'])
def get_status():
    """الحصول على حالة النظام"""
    return jsonify(system.get_system_status())

@app.route('/api/intersection/<signal_id>', methods=['GET'])
def get_intersection(signal_id):
    """الحصول على بيانات تقاطع معين"""
    
    if signal_id not in system.signals:
        return jsonify({'error': 'Not found'}), 404
    
    signal = system.signals[signal_id]
    congestion = system.calculate_congestion_level(signal_id)
    
    return jsonify({
        'signal_id': signal_id,
        'congestion': f"{congestion:.1%}",
        'vehicles': signal.vehicle_count,
        'capacity': signal.capacity,
        'speed': signal.average_speed,
        'phase': signal.current_phase
    })

@app.route('/api/emergency', methods=['POST'])
def report_emergency():
    """إبلاغ عن حالة طوارئ"""
    
    data = request.json
    system.detect_emergency_vehicle(
        data.get('lane'),
        {
            'id': data.get('id'),
            'type': data.get('type'),
            'speed': data.get('speed'),
            'destination': data.get('destination')
        }
    )
    
    # إدارة المسار
    adjustments = system.manage_emergency_route(data.get('id'))
    
    return jsonify({
        'success': True,
        'adjustments': len(adjustments)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

### شاشة موبايل (React/Vue)
```javascript
// App.js
import React, { useState, useEffect } from 'react';

function TrafficApp() {
  const [status, setStatus] = useState(null);
  const [intersections, setIntersections] = useState({});

  useEffect(() => {
    // جلب البيانات كل 5 ثواني
    const interval = setInterval(async () => {
      const response = await fetch('/api/status');
      const data = await response.json();
      setStatus(data);
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app">
      <h1>🚦 نظام إدارة المرور</h1>
      
      {status && (
        <div>
          <p>الازدحام الحالي: {status.average_congestion}</p>
          <p>الحالة: {status.system_health.status}</p>
          
          {Object.entries(status.signals).map(([id, signal]) => (
            <div key={id} className="intersection">
              <h3>{id}</h3>
              <p>الازدحام: {signal.congestion}</p>
              <p>المركبات: {signal.vehicles}/{signal.capacity}</p>
              <p>السرعة: {signal.speed}</p>
              <p>الحالة: {signal.status}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default TrafficApp;
```

---

## 🚀 النشر (Deployment)

### النشر على خادم Linux
```bash
# 1. نسخ الملفات
scp -r /e/Traffic/* user@server:/opt/traffic-system/

# 2. تثبيت المتطلبات
ssh user@server "cd /opt/traffic-system && pip install -r requirements.txt"

# 3. تشغيل الخدمة
ssh user@server "cd /opt/traffic-system && python INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py &"

# 4. مراقبة الخدمة
ssh user@server "tail -f /var/log/traffic-system.log"
```

### Docker Container
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py"]
```

---

## 📚 المراجع والموارد

- [SUMO Traffic Simulation](https://sumo.dlr.de/)
- [OpenStreetMap](https://www.openstreetmap.org/)
- [Dijkstra Algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [Traffic Flow Theory](https://en.wikipedia.org/wiki/Traffic_flow)
- [Green Wave Coordination](https://en.wikipedia.org/wiki/Green_wave)

---

## 💡 نصائح التطوير

1. **استخدم الملفات اللوغ (Logging)**
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   logger = logging.getLogger(__name__)
   logger.debug(f"Congestion at B1: {congestion:.1%}")
   ```

2. **قم بالاختبار المستمر**
   ```python
   # استخدم pytest
   pytest INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py -v
   ```

3. **وثّق الكود جيداً**
   ```python
   def calculate_optimal_phase_duration(self, signal_id: str, phase_id: int) -> float:
       """
       حساب المدة المثلى لمرحلة معينة
       
       Args:
           signal_id: معرف الإشارة (B1, B2, إلخ)
           phase_id: رقم المرحلة (0, 1, 2, ...)
       
       Returns:
           المدة بالثواني
       
       Example:
           duration = controller.calculate_optimal_phase_duration('B1', 0)
           # Returns: 35.5
       """
   ```

4. **استخدم Git للتحكم بالإصدارات**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Intelligent Traffic Signal System"
   git push origin main
   ```

---

**مبروك! أنت الآن جاهز للبدء في التطوير والتخصيص!** 🎉
