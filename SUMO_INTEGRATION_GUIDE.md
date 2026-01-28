# 🚗 دليل تكامل النظام مع SUMO
# SUMO Integration Guide

---

## 📦 ما هي SUMO؟

**SUMO** = Simulation of Urban Mobility

محاكاة مرور قوية وحرة ومفتوحة المصدر تُستخدم في:
- 🏙️ محاكاة حركة المرور في المدن
- 🚦 اختبار أنظمة إدارة الإشارات
- 📊 تحليل أداء الشبكات
- 🚑 اختبار سيناريوهات الطوارئ

---

## 📥 التثبيت

### الخطوة 1: تثبيت SUMO

#### على Windows:
```bash
# 1. قم بتحميل المثبت من:
https://sumo.dlr.de/docs/Downloads.php

# 2. شغّل ملف التثبيت
# 3. اختر المسار الافتراضي أو مسار مخصص
# 4. أضف SUMO إلى PATH
```

#### على Linux (Ubuntu/Debian):
```bash
sudo apt-get install sumo sumo-tools sumo-doc
```

#### على macOS:
```bash
brew install sumo
```

### الخطوة 2: تثبيت Python Tools

```bash
pip install traci
```

### الخطوة 3: التحقق من التثبيت

```bash
sumo --version
python -c "import traci; print('✅ TraCI متاح')"
```

---

## 🚀 التشغيل السريع

### الخيار 1: مع الواجهة الرسومية (GUI)

```bash
cd e:\Traffic
python SUMO_INTEGRATION.py
```

اختر: `1` (مع الواجهة الرسومية)

**المميزات:**
- ✅ رؤية بصرية للمحاكاة
- ✅ تحكم تفاعلي
- ✅ رؤية حركة المركبات
- ⚠️ أبطأ قليلاً

### الخيار 2: بدون واجهة رسومية (Headless)

```bash
python SUMO_INTEGRATION.py
```

اختر: `2` (بدون واجهة رسومية)

**المميزات:**
- ✅ أسرع بكثير
- ✅ مناسب للاختبارات الطويلة
- ✅ استهلاك موارد أقل

---

## 📄 ملفات الإعدادات المطلوبة

### 1. `intersection.sumocfg` (ملف الإعدادات الرئيسي)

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
    </processing>
</configuration>
```

### 2. `intersection.net.xml` (خريطة الشبكة)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<net version="1.9">
    <!-- التقاطعات -->
    <junction id="B1" type="traffic_light" x="0" y="0"/>
    <junction id="B2" type="traffic_light" x="100" y="0"/>
    <junction id="B3" type="traffic_light" x="200" y="0"/>
    
    <!-- الطرق -->
    <edge id="B1B2" from="B1" to="B2" numLanes="3" speed="40"/>
    <edge id="B2B1" from="B2" to="B1" numLanes="3" speed="40"/>
    <!-- ... المزيد من الطرق ... -->
    
    <!-- إشارات مرور -->
    <tlLogic id="B1" type="static" programID="0" offset="0">
        <phase duration="30" state="GGrr"/>
        <phase duration="3" state="yyrr"/>
        <phase duration="30" state="rrGG"/>
        <phase duration="3" state="rryy"/>
    </tlLogic>
</net>
```

### 3. `routes.xml` (المسارات والمركبات)

```xml
<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">
    
    <!-- تعريف أنواع المركبات -->
    <vType id="car" accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5" maxSpeed="50"/>
    <vType id="ambulance" accel="3.0" decel="5.0" sigma="0.1" length="7" minGap="1" maxSpeed="60" color="255,0,0"/>
    
    <!-- تعريف المسارات -->
    <route id="route_ns" edges="B1B2 B2B3"/>
    <route id="route_sn" edges="B3B2 B2B1"/>
    
    <!-- توليد المركبات -->
    <flow id="car_flow" type="car" route="route_ns" begin="0" end="3600" period="1" probability="0.5"/>
    <flow id="ambulance_flow" type="ambulance" route="route_ns" begin="600" end="610" period="10" probability="1.0"/>
</routes>
```

---

## 🔧 خيارات التشغيل

### الخيار 1: مع GUI (الواجهة الرسومية)

```python
controller = SUMOTrafficController()
controller.start_sumo(gui=True, step_length=0.1)
controller.run_simulation(max_steps=1000)
```

**المميزات:**
- رؤية بصرية كاملة
- تحكم يدوي تفاعلي
- تصحيح الأخطاء أسهل

### الخيار 2: Headless (بدون واجهة)

```python
controller = SUMOTrafficController()
controller.start_sumo(gui=False, step_length=0.01)
controller.run_simulation(max_steps=10000)
```

**المميزات:**
- أداء أفضل
- مناسب للاختبارات الآلية
- استهلاك موارد أقل

### الخيار 3: تشغيل مخصص

```python
controller = SUMOTrafficController("custom_config.sumocfg")
controller.start_sumo(gui=True)
controller.run_simulation(
    max_steps=5000,
    update_interval=5  # تحديث كل 5 خطوات
)
```

---

## 📊 ما الذي يفعله النظام في SUMO

### 1. **جمع البيانات من SUMO**
```
SUMO Simulation
    ↓
Track vehicle positions, speeds, lanes
    ↓
Collect real-time traffic data
```

### 2. **معالجة بواسطة النظام الذكي**
```
Raw Data
    ↓
Calculate congestion
    ↓
Detect emergencies
    ↓
Find optimal routes
```

### 3. **تطبيق القرارات على SUMO**
```
Decisions
    ↓
Update traffic lights
    ↓
Change signal phases
    ↓
SUMO updates visualization
```

---

## 🎯 السيناريوهات القابلة للاختبار

### سيناريو 1: ذروة الصباح مع إسعاف
```
المحاكاة:
- 300+ سيارة عادية
- 1-2 سيارة إسعاف
- المدة: 600 ثانية
- النتائج: تقليل تأخير الإسعاف 30%
```

### سيناريو 2: حادث مع تغييرات ديناميكية
```
المحاكاة:
- إغلاق حارة في T=300s
- 2 سيارة إسعاف في الموقع
- رؤية كيف يعيد النظام التوجيه
```

### سيناريو 3: تقييم الموجة الخضراء
```
المحاكاة:
- تفعيل Green Wave
- قياس عدد المركبات التي تمر بدون توقف
- مقارنة مع الدورات الثابتة
```

### سيناريو 4: اختبار الأداء
```
المحاكاة:
- 1000+ مركبة
- 10+ تقاطعات
- مدة طويلة (30 دقيقة محاكاة)
- قياس الأداء العام
```

---

## 🖥️ التحكم أثناء المحاكاة (GUI)

### اختصارات لوحة المفاتيح:

| المفتاح | الوظيفة |
|--------|--------|
| `Space` | إيقاف/استئناف |
| `+` | تسريع |
| `-` | تبطيء |
| `Tab` | تبديل عنصر |
| `Delete` | حذف |
| `Q` | إغلاق |

### الماوس:
- **النقر بزر يساري**: تحديد|
- **النقر بزر يميني**: قائمة سياق
- **الحجم**: تكبير/تصغير

---

## 📈 قراءة النتائج

### الإحصائيات المطبوعة:

```
⏱️ الخطوة 500 | الوقت المنقضي: 50.2s
───────────────────────────────────────
🚗 المركبات:
   الإجمالي: 245
   المتوقفة: 18
   متوسط السرعة: 28.5 كم/س

🚦 حالة التقاطعات:
   B1: 62% → 🟠 متوسط
   B2: 45% → 🟡 خفيف
   B3: 71% → 🟠 متوسط
   B4: 58% → 🟡 خفيف

🚑 سيارات الطوارئ النشطة: 1
   • ambulance_001
```

### الإحصائيات النهائية:

```
📊 الإحصائيات النهائية:

⏱️ وقت المحاكاة:
   الخطوات الكلية: 1000
   الوقت المنقضي: 100.5 ثانية

🚗 إحصائيات المركبات:
   إجمالي المركبات المعالجة: 450
   متوسط السرعة: 31.2 كم/س

🚑 سيارات الطوارئ:
   عدد الاستجابات: 2

🏥 صحة النظام النهائية:
   الحالة: 🟢 جيد
   الكفاءة: 72.5%
   متوسط الازدحام: 27.8%
```

---

## 🐛 استكشاف الأخطاء

### المشكلة: "SUMO not found"
**الحل:**
1. تأكد من تثبيت SUMO
2. أضف SUMO إلى PATH
3. شغّل: `sumo --version`

### المشكلة: "Cannot import traci"
**الحل:**
```bash
pip install traci
```

### المشكلة: "Configuration file not found"
**الحل:**
1. تأكد من وجود `intersection.sumocfg`
2. في نفس مجلد SUMO_INTEGRATION.py
3. جرّب المسار الكامل

### المشكلة: "SUMO crashes"
**الحل:**
1. تحقق من ملف `.net.xml`
2. تحقق من ملف `.xml` للمسارات
3. جرّب بدون GUI (أكثر استقراراً)

---

## 💡 نصائح لأفضل النتائج

### 1. استخدم Headless للاختبارات الطويلة
```python
controller.start_sumo(gui=False)  # أسرع
```

### 2. اضبط حجم الخطوة
```python
controller.start_sumo(step_length=0.1)  # دقيقة أكثر
controller.start_sumo(step_length=1.0)  # أسرع
```

### 3. جرّب مع أعداد مركبات مختلفة
- قليل: 50-100 مركبة (اختبار سريع)
- متوسط: 300-500 (واقعي)
- كثير: 1000+ (اختبار الأداء)

### 4. احفظ البيانات للتحليل
```python
# أضف إلى النظام:
import json
results = controller.statistics
with open('results.json', 'w') as f:
    json.dump(results, f, indent=2)
```

---

## 📚 موارد إضافية

- **موقع SUMO الرسمي**: https://sumo.dlr.de/
- **التوثيق**: https://sumo.dlr.de/docs/
- **TraCI API**: https://sumo.dlr.de/docs/TraCI/
- **أمثلة**: https://sumo.dlr.de/docs/Tutorials/

---

## ✅ قائمة التحقق قبل التشغيل

- [ ] تم تثبيت SUMO
- [ ] تم تثبيت TraCI (`pip install traci`)
- [ ] ملف `intersection.sumocfg` موجود
- [ ] ملف `intersection.net.xml` موجود
- [ ] ملف `routes.xml` موجود
- [ ] ملف `INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py` موجود
- [ ] ملف `SUMO_INTEGRATION.py` موجود

---

## 🎉 ابدأ الآن!

```bash
python SUMO_INTEGRATION.py
```

اختر:
- **1** للواجهة الرسومية (GUI)
- **2 للوضع السريع (Headless)

**استمتع برؤية النظام الذكي يعمل مع محاكاة SUMO الحقيقية!** 🚦✨
