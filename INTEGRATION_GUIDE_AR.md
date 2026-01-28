# 🚦 دليل التكامل مع أنظمة الإشارات المرورية الحقيقية

## نظرة عامة | Overview

هذا الدليل يوضح كيفية تكامل نظام أولوية الإسعاف مع أنظمة الإشارات المرورية الحقيقية (REST API أو Modbus).

**الملفات الرئيسية:**
- `real_traffic_light_controller.py` - المتحكمات بالإشارات (REST/Modbus)
- `ambulance_priority_integration.py` - نظام التكامل المتكامل
- `traffic_light_config.json` - إعدادات الإشارات

---

## الخطوة 1️⃣: تحديد نوع نظام الإشارات

### الخيار A: REST API (الأنظمة الحديثة)

**متى تختار REST API:**
- ✅ أنظمة إدارة حركة مرور حديثة
- ✅ أنظمة قائمة على السحابة
- ✅ أنظمة مع لوحات تحكم ويب
- ✅ تدعم HTTP/HTTPS

**أمثلة:**
```
SCATS (Sydney Coordinated Adaptive Traffic System)
SCOOT (Split Cycle Offset Optimisation Technique)
نظام إدارة حركة المرور الذكية
```

**تحديث الإعدادات:**
```json
{
  "controller_type": "rest_api",
  "rest_api": {
    "url": "http://your-traffic-api.com/api",
    "api_key": "your-api-key-here",
    "timeout": 5
  }
}
```

### الخيار B: Modbus TCP (الأنظمة القديمة)

**متى تختار Modbus:**
- ✅ أنظمة حكومية قديمة
- ✅ أنظمة صناعية تراثية
- ✅ أجهزة بدون واجهة ويب
- ✅ تتصل عبر شبكة محلية

**تحديث الإعدادات:**
```json
{
  "controller_type": "modbus",
  "modbus": {
    "host": "192.168.1.100",
    "port": 502,
    "slave_id": 1,
    "timeout": 5
  }
}
```

---

## الخطوة 2️⃣: الحصول على معلومات الإشارات

### المعلومات المطلوبة لكل إشارة:

#### أ) المعرّف (Signal ID)
```
مثال: "B1", "Junction_North_1", "TLS_Downtown"
استخدم معرف فريد لكل إشارة
```

#### ب) الموقع الجغرافي
```json
{
  "latitude": 48.2081,
  "longitude": 16.3738
}
```

#### ج) مراحل الإشارة (Traffic Phases)
```json
{
  "green_phases": {
    "north": 0,
    "south": 0,
    "east": 1,
    "west": 1
  }
}
```

**شرح:**
- Phase 0: أخضر N-S، أحمر E-W
- Phase 1: أحمر N-S، أخضر E-W
- Phase 2: أصفر / انتقالي

#### د) مدة الأولوية
```json
{
  "priority_duration": 30
}
```

**التوصيات:**
- Intersection عادي: 25-30 ثانية
- مدخل مستشفى: 30-40 ثانية
- شارع سريع: 20-25 ثانية

---

## الخطوة 3️⃣: اختبار الاتصال

### اختبار REST API

```python
import requests
import json

API_URL = "http://your-traffic-api.com/api"
API_KEY = "your-api-key"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# اختبر الاتصال
try:
    response = requests.get(
        f"{API_URL}/signals",
        headers=headers,
        timeout=5
    )
    
    if response.status_code == 200:
        print("✅ API Connection successful!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"❌ API Error: {response.status_code}")
        print(response.text)
        
except requests.exceptions.ConnectionError:
    print("❌ Cannot reach API server")
except Exception as e:
    print(f"❌ Error: {e}")
```

### اختبار Modbus

```python
from pymodbus.client import ModbusTcpClient

client = ModbusTcpClient(
    host="192.168.1.100",
    port=502,
    timeout=5
)

try:
    if client.connect():
        print("✅ Modbus Connection successful!")
        
        # اقرأ حالة الإشارة من register 100
        result = client.read_holding_registers(100, 1, slave=1)
        print(f"Signal Phase: {result.registers[0]}")
        
    else:
        print("❌ Cannot connect to Modbus server")
        
finally:
    client.close()
```

---

## الخطوة 4️⃣: التكامل مع نظام الكشف

### الاستخدام الأساسي

```python
from ambulance_priority_integration import AmbulancePriorityIntegrator

# إنشاء النظام
integrator = AmbulancePriorityIntegrator(
    config_file="traffic_light_config.json"
)

# تهيئة
if not integrator.initialize():
    print("❌ Initialization failed")
    exit(1)

# عندما يتم كشف سيارة إسعاف:
ambulance_data = {
    "id": "ambulance_001",
    "distance_to_nearest_signal": 150,  # متر
    "nearest_signal_id": "B1",
    "speed": 15.5  # م/ث
}

if integrator.process_ambulance_detection(ambulance_data):
    print("✅ Priority activated!")
else:
    print("❌ Could not activate priority")

# تنظيف الأولويات المنتهية
integrator.cleanup_expired_priorities()

# الإغلاق
integrator.shutdown()
```

### التكامل مع نظام GPS الحقيقي

```python
from ambulance_priority_integration import AmbulancePriorityIntegrator
from gps_source import JSONFileGPSSource
from gps_location_calculator import calculate_distance

# إعداد النظام
integrator = AmbulancePriorityIntegrator()
gps_source = JSONFileGPSSource("gps_data.json")

integrator.initialize()

# حلقة المراقبة الرئيسية
while True:
    # احصل على بيانات GPS
    vehicles = gps_source.get_vehicles()
    
    for vehicle_id, position in vehicles.items():
        # تحقق من أن السيارة إسعاف
        if position.get("type") == "ambulance":
            
            # اعثر على أقرب إشارة
            nearest_signal = find_nearest_signal(
                position["latitude"],
                position["longitude"],
                integrator.config["signals"]
            )
            
            if nearest_signal:
                distance = calculate_distance(
                    position["latitude"],
                    position["longitude"],
                    nearest_signal["latitude"],
                    nearest_signal["longitude"]
                )
                
                # معالجة الكشف
                integrator.detect_ambulance(
                    ambulance_id=vehicle_id,
                    distance_to_signal=distance,
                    signal_id=nearest_signal["id"],
                    speed=position.get("speed", 0)
                )
    
    # تنظيف
    integrator.cleanup_expired_priorities()
    
    time.sleep(1)  # تحديث كل ثانية
```

---

## الخطوة 5️⃣: معالجة الأخطاء

### الأخطاء الشائعة وحلولها

#### ❌ خطأ: "Connection refused"
```
السبب: لا يمكن الوصول لخادم API/Modbus
الحل:
1. تحقق من أن الخادم يعمل
2. تحقق من عنوان IP والمنفذ
3. تحقق من جدار الحماية
```

#### ❌ خطأ: "Unauthorized (401)"
```
السبب: مفتاح API غير صحيح
الحل:
1. تحقق من مفتاح API في الإعدادات
2. تحقق من صلاحية المفتاح
3. جدد المفتاح إن لزم الأمر
```

#### ❌ خطأ: "Invalid phase number"
```
السبب: رقم مرحلة غير موجود في الإشارة
الحل:
1. تحقق من `inspect_phases.py`
2. تحديث أرقام المراحل في الإعدادات
```

#### ❌ خطأ: "Timeout"
```
السبب: الخادم لا يستجيب بسرعة
الحل:
1. زيادة `timeout` في الإعدادات
2. تحقق من سرعة الشبكة
3. تقليل تكرار الطلبات
```

### معالجة الأخطاء البرمجية

```python
try:
    integrator.activate_priority("ambulance_001", "B1")
except ValueError as e:
    print(f"❌ Configuration error: {e}")
except ConnectionError as e:
    print(f"❌ Network error: {e}")
except TimeoutError as e:
    print(f"❌ Timeout: {e}")
except Exception as e:
    print(f"❌ Unexpected error: {e}")
```

---

## الخطوة 6️⃣: المراقبة والتسجيل

### عرض حالة النظام

```python
status = integrator.get_system_status()

print(f"Status: {status['status']}")
print(f"Active Signals: {status['active_signals']}")
print(f"Active Priorities: {status['active_priorities']}")

# تفاصيل كل إشارة
for signal_id, signal_status in status['signals'].items():
    print(f"\n{signal_id}:")
    print(f"  Phase: {signal_status['phase']}")
    print(f"  Priority: {signal_status['priority']}")
    print(f"  Time Remaining: {signal_status['time_remaining']}s")
```

### تسجيل الأحداث

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ambulance_priority.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# سيتم تسجيل جميع الأحداث تلقائياً:
# ✅ Priority activated
# 🟡 Priority already active
# 🟢 Priority timeout
# ❌ Errors
```

---

## الخطوة 7️⃣: الاختبار والتحقق

### قائمة اختبار النشر

- [ ] تحقق من إعدادات الاتصال
- [ ] اختبر الاتصال بـ API/Modbus
- [ ] تحقق من معرفات الإشارات
- [ ] اختبر تفعيل الأولوية يدوياً
- [ ] اختبر إلغاء الأولوية
- [ ] اختبر انتهاء الأولوية التلقائي
- [ ] اختبر مع سيارتي إسعاف
- [ ] تحقق من السجلات
- [ ] اختبر من حالات الخطأ

### سيناريوهات الاختبار

#### السيناريو 1: إسعاف واحد على إشارة واحدة
```python
# الإسعاف يقترب من B1
ambulance_1 = {
    "id": "ambulance_001",
    "distance_to_nearest_signal": 150,
    "nearest_signal_id": "B1",
    "speed": 15.0
}

integrator.process_ambulance_detection(ambulance_1)
# ✅ Expected: B1 goes green for ambulance
```

#### السيناريو 2: إسعاف متعدد على إشارات مختلفة
```python
ambulance_1 = {"id": "ambulance_001", ..., "nearest_signal_id": "B1"}
ambulance_2 = {"id": "ambulance_002", ..., "nearest_signal_id": "B0"}

integrator.process_ambulance_detection(ambulance_1)
integrator.process_ambulance_detection(ambulance_2)
# ✅ Expected: Both B1 and B0 activate priority
```

#### السيناريو 3: إنتهاء الأولوية
```python
# فعل الأولوية
integrator.activate_priority("ambulance_001", "B1")

# انتظر 70 ثانية (يزيد عن timeout 60s)
time.sleep(70)

# تنظيف
integrator.cleanup_expired_priorities()
# ✅ Expected: B1 returns to normal phase
```

---

## الخطوة 8️⃣: النشر على الإنتاج

### متطلبات الإنتاج

```
✅ اتصال شبكة مستقر (99.9% uptime)
✅ خادم مخصص أو VM
✅ نسخ احتياطية للإعدادات
✅ مراقبة على مدار الساعة
✅ فريق دعم متاح
✅ نظام لوحة تحكم
✅ سجلات مفصلة
✅ خطة الطوارئ
```

### ملف البدء الإنتاجي

```bash
#!/bin/bash

# تفعيل البيئة الافتراضية
source venv/bin/activate

# بدء النظام
python ambulance_priority_integration.py \
  --config traffic_light_config.json \
  --log-level INFO \
  --dashboard-port 8080 \
  --pid-file ambulance_priority.pid

# إعادة التوجيه
nohup python ambulance_priority_integration.py > ambulance_priority.log 2>&1 &
echo $! > ambulance_priority.pid
```

### مراقبة صحة النظام

```python
import requests
import json
from datetime import datetime

def check_system_health(config):
    """تحقق من صحة النظام كل 5 دقائق"""
    
    try:
        # اختبر API
        response = requests.get(
            f"{config['rest_api']['url']}/health",
            timeout=5
        )
        
        if response.status_code != 200:
            send_alert(f"⚠️ API Health Check Failed: {response.status_code}")
            return False
        
        # اختبر اتصال الإشارات
        status = integrator.get_system_status()
        
        if status['status'] != 'running':
            send_alert("⚠️ System Not Running")
            return False
        
        # سجل حالة النظام
        with open('health_log.json', 'a') as f:
            f.write(json.dumps({
                'timestamp': datetime.now().isoformat(),
                'status': 'healthy',
                'active_signals': status['active_signals']
            }) + '\n')
        
        return True
        
    except Exception as e:
        send_alert(f"❌ Health Check Error: {e}")
        return False

def send_alert(message):
    """إرسال تنبيه للمسؤولين"""
    # التكامل مع نظام التنبيهات
    print(f"🚨 ALERT: {message}")
    # إرسال بريد إلكتروني أو رسالة SMS
```

---

## 📞 دعم إضافي

### للمشاكل الشائعة:
1. اقرأ السجلات: `ambulance_priority.log`
2. تحقق من الإعدادات: `traffic_light_config.json`
3. اختبر الاتصال: اشغل الاختبار أعلاه

### للمساعدة:
- 📧 البريد الإلكتروني: support@traffic.system
- 💬 قناة Slack: #traffic-emergency
- 📞 الهاتف: +43 (emergency line)

---

**النسخة:** 1.0  
**آخر تحديث:** 2024  
**الحالة:** جاهز للإنتاج ✅
