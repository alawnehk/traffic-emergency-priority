#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
فحص وتثبيت SUMO
SUMO Installation Check & Setup

يتحقق من:
✓ وجود SUMO
✓ وجود TraCI
✓ الملفات المطلوبة
"""

import os
import sys
import subprocess
import platform


def check_sumo_installed():
    """التحقق من تثبيت SUMO"""
    
    print("🔍 جاري التحقق من تثبيت SUMO...")
    print()
    
    try:
        result = subprocess.run(['sumo', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            version_line = result.stdout.strip().split('\n')[0]
            print(f"✅ SUMO مثبت")
            print(f"   {version_line}")
            return True
    except FileNotFoundError:
        pass
    
    try:
        result = subprocess.run(['sumo-gui', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            version_line = result.stdout.strip().split('\n')[0]
            print(f"✅ SUMO GUI مثبت")
            print(f"   {version_line}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ SUMO غير مثبت أو غير موجود في PATH")
    print()
    print("تعليمات التثبيت:")
    print("1. قم بتحميل SUMO من: https://sumo.dlr.de/docs/Downloads.php")
    print("2. ثبّت SUMO")
    print("3. أضف SUMO إلى متغير PATH")
    print()
    
    return False


def check_traci_installed():
    """التحقق من تثبيت TraCI"""
    
    print("🔍 جاري التحقق من TraCI...")
    print()
    
    try:
        import traci
        print(f"✅ TraCI مثبت")
        print(f"   الإصدار: {traci.__version__ if hasattr(traci, '__version__') else 'Unknown'}")
        return True
    except ImportError:
        print("❌ TraCI غير مثبت")
        print()
        print("تعليمات التثبيت:")
        print("  pip install traci")
        print()
        return False


def check_required_files():
    """التحقق من الملفات المطلوبة"""
    
    print("🔍 جاري التحقق من الملفات المطلوبة...")
    print()
    
    required_files = {
        'INTELLIGENT_TRAFFIC_SIGNAL_SYSTEM.py': 'النظام الذكي',
        'SUMO_INTEGRATION.py': 'تكامل SUMO',
        'intersection.sumocfg': 'إعدادات SUMO',
        'intersection.net.xml': 'خريطة الشبكة',
        'routes.xml': 'المسارات والمركبات'
    }
    
    all_present = True
    
    for filename, description in required_files.items():
        if os.path.exists(filename):
            print(f"✅ {filename}")
            print(f"   └─ {description}")
        else:
            print(f"⚠️ {filename}")
            print(f"   └─ {description} (غير موجود)")
            all_present = False
    
    print()
    return all_present


def suggest_missing_files():
    """اقتراح إنشاء الملفات الناقصة"""
    
    if not os.path.exists('intersection.sumocfg'):
        print("📝 إنشاء intersection.sumocfg...")
        
        config = '''<?xml version="1.0" encoding="UTF-8"?>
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
'''
        with open('intersection.sumocfg', 'w') as f:
            f.write(config)
        print("✅ تم إنشاء intersection.sumocfg")
    
    if not os.path.exists('intersection.net.xml'):
        print("📝 إنشاء intersection.net.xml...")
        
        net = '''<?xml version="1.0" encoding="UTF-8"?>
<net version="1.9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
     xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/net_file.xsd">
    
    <!-- Junctions -->
    <junction id="B1" type="traffic_light" x="0.0" y="0.0" incLanes="" intLanes="" shape=""/>
    <junction id="B2" type="traffic_light" x="500.0" y="0.0" incLanes="" intLanes="" shape=""/>
    <junction id="B3" type="traffic_light" x="1000.0" y="0.0" incLanes="" intLanes="" shape=""/>
    
    <!-- Edges -->
    <edge id="B1B2" from="B1" to="B2" priority="1" numLanes="3" speed="40.0" length="500" shape="0,0 500,0"/>
    <edge id="B2B1" from="B2" to="B1" priority="1" numLanes="3" speed="40.0" length="500" shape="500,0 0,0"/>
    <edge id="B2B3" from="B2" to="B3" priority="1" numLanes="3" speed="40.0" length="500" shape="500,0 1000,0"/>
    <edge id="B3B2" from="B3" to="B2" priority="1" numLanes="3" speed="40.0" length="500" shape="1000,0 500,0"/>
    
    <!-- Traffic Lights -->
    <tlLogic id="B1" type="static" programID="0" offset="0">
        <phase duration="30" state="GGGrrr"/>
        <phase duration="5" state="yyyrrr"/>
        <phase duration="30" state="rrrGGG"/>
        <phase duration="5" state="rrryyyyyy"/>
    </tlLogic>
    
    <tlLogic id="B2" type="static" programID="0" offset="0">
        <phase duration="30" state="GGGrrr"/>
        <phase duration="5" state="yyyrrr"/>
        <phase duration="30" state="rrrGGG"/>
        <phase duration="5" state="rrryyyyyy"/>
    </tlLogic>
    
    <tlLogic id="B3" type="static" programID="0" offset="0">
        <phase duration="30" state="GGGrrr"/>
        <phase duration="5" state="yyyrrr"/>
        <phase duration="30" state="rrrGGG"/>
        <phase duration="5" state="rrryyyyyy"/>
    </tlLogic>
</net>
'''
        with open('intersection.net.xml', 'w') as f:
            f.write(net)
        print("✅ تم إنشاء intersection.net.xml")
    
    if not os.path.exists('routes.xml'):
        print("📝 إنشاء routes.xml...")
        
        routes = '''<?xml version="1.0" encoding="UTF-8"?>
<routes xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
        xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/routes_file.xsd">
    
    <!-- Vehicle Types -->
    <vType id="car" accel="2.6" decel="4.5" sigma="0.5" length="5" minGap="2.5" maxSpeed="50" color="0,0,255"/>
    <vType id="ambulance" accel="3.0" decel="5.0" sigma="0.1" length="7" minGap="1.0" maxSpeed="60" color="255,0,0"/>
    
    <!-- Routes -->
    <route id="route1" edges="B1B2 B2B3"/>
    <route id="route2" edges="B3B2 B2B1"/>
    
    <!-- Vehicle Flows -->
    <flow id="cars_1_2" type="car" route="route1" begin="0" end="3600" period="2" probability="0.5"/>
    <flow id="cars_2_1" type="car" route="route2" begin="0" end="3600" period="2" probability="0.5"/>
    
    <!-- Ambulance Events -->
    <flow id="ambulance_1" type="ambulance" route="route1" begin="300" end="310" period="15"/>
    <flow id="ambulance_2" type="ambulance" route="route2" begin="1200" end="1210" period="15"/>
</routes>
'''
        with open('routes.xml', 'w') as f:
            f.write(routes)
        print("✅ تم إنشاء routes.xml")
    
    print()


def print_summary():
    """طباعة ملخص الفحص"""
    
    print("\n" + "=" * 70)
    print("📊 ملخص الفحص")
    print("=" * 70)
    print()
    
    sumo_ok = check_sumo_installed()
    print()
    
    traci_ok = check_traci_installed()
    print()
    
    files_ok = check_required_files()
    print()
    
    if sumo_ok and traci_ok and files_ok:
        print("✅ جميع المتطلبات موجودة!")
        print()
        print("يمكنك الآن تشغيل:")
        print("  python SUMO_INTEGRATION.py")
        return True
    
    else:
        print("⚠️ توجد بعض المشاكل:")
        if not sumo_ok:
            print("  • SUMO غير مثبت")
        if not traci_ok:
            print("  • TraCI غير مثبت")
        if not files_ok:
            print("  • بعض الملفات ناقصة (سيتم إنشاؤها)")
        print()
        print("اتبع التعليمات أعلاه لتصحيح المشاكل")
        return False


def main():
    """البرنامج الرئيسي"""
    
    print("\n" + "=" * 70)
    print("🔧 فحص وتثبيت SUMO")
    print("SUMO Installation Check & Setup")
    print("=" * 70)
    print()
    
    # الفحص
    sumo_ok = check_sumo_installed()
    print()
    
    traci_ok = check_traci_installed()
    print()
    
    files_ok = check_required_files()
    print()
    
    # إنشاء الملفات الناقصة
    if not files_ok:
        print("📝 جاري إنشاء الملفات الناقصة...")
        print()
        suggest_missing_files()
    
    # الملخص
    if sumo_ok and traci_ok:
        print("✅ جميع المتطلبات موجودة!")
        print()
        print("🚀 يمكنك الآن تشغيل:")
        print("   python SUMO_INTEGRATION.py")
        return 0
    
    else:
        print("⚠️ المتطلبات غير مكتملة")
        print()
        
        if not sumo_ok:
            print("1️⃣ تثبيت SUMO:")
            print("   Windows:")
            print("     • حمّل من: https://sumo.dlr.de/docs/Downloads.php")
            print("     • شغّل المثبت")
            print("     • أضفه إلى PATH")
            print()
            print("   Linux (Ubuntu/Debian):")
            print("     sudo apt-get install sumo sumo-tools")
            print()
            print("   macOS:")
            print("     brew install sumo")
            print()
        
        if not traci_ok:
            print("2️⃣ تثبيت TraCI:")
            print("   pip install traci")
            print()
        
        print("بعد التثبيت، شغّل هذا الملف مرة أخرى للتحقق")
        return 1


if __name__ == '__main__':
    sys.exit(main())
