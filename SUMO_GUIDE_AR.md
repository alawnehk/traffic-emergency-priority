# 🚦 دليل تكامل SUMO الشامل
# 🔗 SUMO Integration Complete Guide

## المحتويات / Table of Contents

1. [ما هو SUMO؟](#ما-هو-sumo)
2. [التثبيت](#التثبيت)
3. [البدء السريع](#البدء-السريع)
4. [الملفات المطلوبة](#الملفات-المطلوبة)
5. [تشغيل المحاكاة](#تشغيل-المحاكاة)
6. [استكشاف الأخطاء](#استكشاف-الأخطاء)
7. [نصائح متقدمة](#نصائح-متقدمة)

---

## ما هو SUMO؟

**SUMO** = **S**imulation **O**f **U**rban **M**obility

محاكاة مفتوحة المصدر لحركة المرور الحضرية:

✅ محاكاة واقعية لآلاف المركبات
✅ إشارات مرور ديناميكية
✅ كشف المركبات الإسعافية
✅ قياس التأخير والازدحام
✅ واجهة رسومية (GUI) وخيار بدون واجهة (headless)

---

## التثبيت

### خيار 1: فحص التثبيت التلقائي (موصى به)

```bash
python CHECK_SUMO_SETUP.py
```

يتحقق من:
- ✓ SUMO مثبت؟
- ✓ TraCI مثبت؟
- ✓ الملفات المطلوبة موجودة؟

### خيار 2: التثبيت اليدوي

#### على Windows

1. حمّل SUMO من: https://sumo.dlr.de/docs/Downloads.php
2. شغّل المثبت (SUMO-1.19.0-win64.msi)
3. تثبيت TraCI:
   ```bash
   pip install traci
   ```
4. تحقق من التثبيت:
   ```bash
   sumo --version
   ```

#### على Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install sumo sumo-tools sumo-doc

pip install traci
```

#### على macOS

```bash
brew install sumo

pip install traci
```

---

## البدء السريع

### الخطوة 1: التحقق من المتطلبات

```bash
python CHECK_SUMO_SETUP.py
```

الناتج المتوقع:
```
✅ SUMO مثبت
✅ TraCI مثبت
✅ intersection.sumocfg
✅ intersection.net.xml
✅ routes.xml
```

### الخطوة 2: تشغيل المحاكاة

#### مع الواجهة الرسومية (GUI) - موصى به للبدء

```bash
python SUMO_TRAFFIC_INTEGRATION.py --mode gui
```

النافذة تظهر:
- 🗺️ خريطة التقاطعات
- 🚗 المركبات الزرقاء (سيارات عادية)
- 🚑 المركبات الحمراء (سيارات إسعاف)
- 🚦 إشارات المرور

التحكم:
- **P**: توقيف/استئناف
- **Mouse Scroll**: تكبير/تصغير
- **Right-click Drag**: تحريك الخريطة

#### بدون واجهة (Headless) - أسرع وللتجارب

```bash
python SUMO_TRAFFIC_INTEGRATION.py --mode headless --steps 5000
```

الناتج:
```
Step  100 | Vehicles: 145 | 🚦 Normal operation
Step  200 | Vehicles: 287 | 🚑 Priorities: B1
Step  300 | Vehicles: 298 | 🚦 Normal operation
...
```

---

## الملفات المطلوبة

### 1. intersection.sumocfg
**دور**: إعدادات SUMO الرئيسية

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
               xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="intersection.net.xml"/>
        <route-files value="routes.xml"/>
    </input>
    <time>
        <begin value="0"/>
        <end value="3600"/>
    </time>
    <processing>
        <ignore-route-errors value="true"/>
        <ignore-junction-errors value="true"/>
    </processing>
</configuration>
```

### 2. intersection.net.xml
**دور**: تعريف الشبكة (التقاطعات والممرات والإشارات)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<net version="1.9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <!-- تقاطعات -->
    <junction id="B1" type="traffic_light" x="0.0" y="0.0"/>
    <junction id="B2" type="traffic_light" x="500.0" y="0.0"/>
    
    <!-- طرق/ممرات -->
    <edge id="B1B2" from="B1" to="B2" numLanes="3" speed="40.0"/>
    <edge id="B2B1" from="B2" to="B1" numLanes="3" speed="40.0"/>
    
    <!-- إشارات مرور -->
    <tlLogic id="B1" type="static" programID="0">
        <phase duration="30" state="GGGrrr"/>
        <phase duration="5" state="yyyrrr"/>
        <phase duration="30" state="rrrGGG"/>
        <phase duration="5" state="rrryyyyyy"/>
    </tlLogic>
</net>
```

**شرح الحالات (States)**:
- `G` = أخضر (أضواء خضراء)
- `y` = أصفر (تحذير)
- `r` = أحمر (توقف)

مثال: `GGGrrr` = 3 ممرات خضراء، 3 ممرات حمراء

### 3. routes.xml
**دور**: تعريف أنواع المركبات والمسارات والتدفقات

```xml
<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
    <!-- أنواع المركبات -->
    <vType id="car" accel="2.6" decel="4.5" length="5" maxSpeed="50" color="0,0,255"/>
    <vType id="ambulance" accel="3.0" decel="5.0" length="7" maxSpeed="60" color="255,0,0"/>
    
    <!-- المسارات -->
    <route id="route1" edges="B1B2 B2B3"/>
    <route id="route2" edges="B3B2 B2B1"/>
    
    <!-- تدفقات المركبات -->
    <flow id="cars_1_2" type="car" route="route1" begin="0" end="3600" period="2"/>
    <flow id="ambulance_1" type="ambulance" route="route1" begin="300" end="310" period="15"/>
</routes>
```

---

## تشغيل المحاكاة

### الأوامر الأساسية

```bash
# مع الواجهة الرسومية
python SUMO_TRAFFIC_INTEGRATION.py --mode gui

# بدون واجهة (سريع)
python SUMO_TRAFFIC_INTEGRATION.py --mode headless

# عدد خطوات مخصص
python SUMO_TRAFFIC_INTEGRATION.py --mode headless --steps 5000

# مع الإخراج التفصيلي
python SUMO_TRAFFIC_INTEGRATION.py --mode headless --verbose

# ملف إعدادات مخصص
python SUMO_TRAFFIC_INTEGRATION.py --config my_config.sumocfg
```

### فهم الناتج

#### بدء المحاكاة

```
🚀 Starting SUMO (headless mode)...
✅ SUMO started successfully

======================================================================
🚗 Simulation running... (max 1000 steps)
======================================================================
```

#### أثناء المحاكاة

```
Step  100 | Vehicles: 145 | 🚦 Normal operation
Step  200 | Vehicles: 287 | 🚑 Priorities: B1
Step  300 | Vehicles: 298 | 🚦 Normal operation

🚑 [B1] Priority activated for ambulance_0
   ├─ Speed: 15.2 m/s
   ├─ Distance: 45.3 m
   └─ Duration: 15s

🚦 [B1] Priority ended, returning to normal
```

#### النتائج النهائية

```
======================================================================
📊 Final Statistics
======================================================================

Total Vehicles: 487
Ambulances: 2
Total Stops: 3245
Total Wait Time: 45823.5 seconds
Total Distance: 245623.1 meters

Ambulance Detections: 4
Priority Activations: 4

Average Stops per Vehicle: 6.66
Average Wait Time per Vehicle: 94.12 seconds
```

---

## استكشاف الأخطاء

### مشكلة: "SUMO binary 'sumo-gui' not found"

**الحل**:
```bash
# تحقق من التثبيت
sumo --version

# أضف SUMO إلى PATH (Windows)
# ثم أعد تشغيل PowerShell/Command Prompt
```

### مشكلة: "ModuleNotFoundError: No module named 'traci'"

**الحل**:
```bash
pip install traci
```

أو إذا كنت تستخدم conda:
```bash
conda install -c conda-forge traci
```

### مشكلة: "intersection.net.xml not found"

**الحل**:
```bash
# قم بتشغيل فحص الإعداد
python CHECK_SUMO_SETUP.py

# سيقوم بإنشاء الملفات تلقائياً
```

### مشكلة: المحاكاة بطيئة جداً

**الحل**:
```bash
# استخدم headless بدلاً من GUI
python SUMO_TRAFFIC_INTEGRATION.py --mode headless

# قلل عدد المركبات في routes.xml
# غيّر period من 2 إلى 5 (أقل مركبات)
```

### مشكلة: لا توجد مركبات إسعافية في المحاكاة

**الحل**:
```xml
<!-- تأكد من وجود هذا في routes.xml -->
<vType id="ambulance" accel="3.0" decel="5.0" maxSpeed="60" color="255,0,0"/>
<flow id="ambulance_1" type="ambulance" route="route1" begin="300" end="310" period="15"/>
```

---

## نصائح متقدمة

### 1. تخصيص المركبات الإسعافية

في `routes.xml`:
```xml
<!-- مركبة إسعافية واحدة محددة بالوقت -->
<vehicle id="ambulance_fast" type="ambulance" route="route1" depart="300"/>

<!-- عدة مركبات إسعافية في أوقات مختلفة -->
<vehicle id="ambulance_1" type="ambulance" route="route1" depart="300"/>
<vehicle id="ambulance_2" type="ambulance" route="route2" depart="600"/>
<vehicle id="ambulance_3" type="ambulance" route="route1" depart="900"/>
```

### 2. مراقبة مركبة محددة

```python
# في SUMO_TRAFFIC_INTEGRATION.py
ambulance_id = 'ambulance_0'
pos = traci.vehicle.getLanePosition(ambulance_id)
speed = traci.vehicle.getSpeed(ambulance_id)
print(f"Position: {pos}, Speed: {speed}")
```

### 3. تغيير إشارات المرور ديناميكياً

```python
# تغيير المرحلة الحالية
traci.trafficlight.setPhase('B1', 0)  # اذهب للمرحلة 0

# تغيير مدة المرحلة
traci.trafficlight.setPhaseDuration('B1', 20)  # 20 ثانية

# الحصول على جميع المراحل
phases = traci.trafficlight.getAllProgramLogics('B1')
```

### 4. مراقبة جميع المركبات

```python
# الحصول على جميع معرّفات المركبات
vehicle_ids = traci.vehicle.getIDList()

# معلومات عن كل مركبة
for vid in vehicle_ids:
    vtype = traci.vehicle.getTypeID(vid)
    lane = traci.vehicle.getLaneID(vid)
    speed = traci.vehicle.getSpeed(vid)
    distance = traci.vehicle.getDistance(vid)
    
    print(f"{vid}: {vtype} @ {lane} ({speed:.1f} m/s)")
```

### 5. حفظ البيانات في ملف

```python
import json

# في نهاية المحاكاة
data = {
    'total_vehicles': 487,
    'total_ambulances': 2,
    'total_stops': 3245,
    'priority_activations': 4
}

with open('simulation_results.json', 'w') as f:
    json.dump(data, f, indent=2)
```

### 6. مقارنة النتائج (مع/بدون أولوية)

```bash
# تشغيل 1: مع نظام الأولوية
python SUMO_TRAFFIC_INTEGRATION.py --mode headless --steps 3600 > with_priority.txt

# تشغيل 2: بدون نظام الأولوية (تعديل الكود)
# ثم:
python SUMO_TRAFFIC_INTEGRATION.py --mode headless --steps 3600 > without_priority.txt

# مقارنة النتائج
diff with_priority.txt without_priority.txt
```

---

## الموارد

- **الموقع الرسمي**: https://sumo.dlr.de/
- **التوثيق**: https://sumo.dlr.de/docs/
- **TraCI API**: https://sumo.dlr.de/docs/TraCI/
- **أمثلة**: https://github.com/eclipse-sumo/sumo/tree/master/examples

---

## ملاحظات مهمة

### أداء المحاكاة

| الوضع | السرعة | الملاحظات |
|------|-------|---------|
| GUI | بطيء (10-30 خطوة/ثانية) | جيد للاختبار المرئي |
| Headless | سريع (100-500 خطوة/ثانية) | جيد للتجارب |
| بدون GUI | أسرع (500+ خطوة/ثانية) | مثالي للبيانات الضخمة |

### حجم الشبكة

- **صغير**: 1-5 تقاطعات، 100-300 مركبة
- **متوسط**: 5-20 تقاطع، 300-1000 مركبة
- **كبير**: 20+ تقاطع، 1000+ مركبة

### ذاكرة النظام

- **صغير**: 500 MB
- **متوسط**: 1-2 GB
- **كبير**: 2-4 GB+

---

## الخطوات التالية

1. ✅ تشغيل `CHECK_SUMO_SETUP.py`
2. ✅ تشغيل المحاكاة مع GUI للتصور
3. ✅ تجربة headless للأداء
4. ✅ تعديل المعاملات (vehicle counts, speeds, etc.)
5. ✅ قياس تأثير نظام الأولوية
6. ✅ تحليل النتائج والإحصائيات

---

**استمتع بالمحاكاة! 🚦🚗**
