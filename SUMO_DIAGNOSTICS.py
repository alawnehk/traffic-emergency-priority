#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🔧 برنامج تشخيص SUMO والمحاكاة
SUMO Diagnostic & Network Analyzer

يفحص:
✓ تثبيت SUMO
✓ ملفات الإعدادات
✓ شبكة التقاطعات
✓ المركبات والمسارات
✓ إشارات المرور والمراحل
"""

import os
import sys
import xml.etree.ElementTree as ET
import json
from pathlib import Path


class SUMODiagnostics:
    """فئة التشخيص الشاملة"""
    
    def __init__(self):
        self.issues = []
        self.warnings = []
        self.info = []
    
    def check_config_file(self, config_path='intersection.sumocfg'):
        """فحص ملف الإعدادات الرئيسي"""
        
        print("\n" + "="*70)
        print(f"🔍 Checking {config_path}")
        print("="*70)
        
        if not os.path.exists(config_path):
            self.issues.append(f"Config file not found: {config_path}")
            print(f"❌ {config_path} not found")
            return False
        
        print(f"✅ {config_path} exists")
        
        try:
            tree = ET.parse(config_path)
            root = tree.getroot()
            
            # فحص العناصر الأساسية
            input_elem = root.find('input')
            if input_elem is None:
                self.warnings.append("No input element in config")
            else:
                # فحص ملفات الشبكة والمسارات
                net_file = input_elem.find('net-file')
                route_files = input_elem.find('route-files')
                
                if net_file is not None:
                    net_path = net_file.get('value', '')
                    print(f"  Network file: {net_path}")
                    if not os.path.exists(net_path):
                        self.issues.append(f"Network file not found: {net_path}")
                        print(f"    ❌ NOT FOUND")
                    else:
                        print(f"    ✅ Found")
                
                if route_files is not None:
                    route_path = route_files.get('value', '')
                    print(f"  Routes file: {route_path}")
                    if not os.path.exists(route_path):
                        self.issues.append(f"Routes file not found: {route_path}")
                        print(f"    ❌ NOT FOUND")
                    else:
                        print(f"    ✅ Found")
            
            return True
        
        except Exception as e:
            self.issues.append(f"Error parsing {config_path}: {e}")
            print(f"❌ Error parsing: {e}")
            return False
    
    def check_network_file(self, net_path='intersection.net.xml'):
        """فحص ملف الشبكة"""
        
        print("\n" + "="*70)
        print(f"🌐 Analyzing {net_path}")
        print("="*70)
        
        if not os.path.exists(net_path):
            self.issues.append(f"Network file not found: {net_path}")
            print(f"❌ {net_path} not found")
            return False
        
        print(f"✅ {net_path} exists")
        
        try:
            tree = ET.parse(net_path)
            root = tree.getroot()
            
            # فحص التقاطعات
            junctions = root.findall('junction')
            print(f"\n📍 Junctions: {len(junctions)}")
            
            traffic_lights = [j for j in junctions 
                            if j.get('type') == 'traffic_light']
            print(f"   Traffic Lights: {len(traffic_lights)}")
            
            for tl in traffic_lights[:5]:  # أول 5 فقط
                jid = tl.get('id', 'Unknown')
                print(f"   - {jid}")
            
            if len(traffic_lights) > 5:
                print(f"   ... and {len(traffic_lights) - 5} more")
            
            # فحص الطرق
            edges = root.findall('edge')
            print(f"\n🛣️  Edges (Roads): {len(edges)}")
            
            total_lanes = 0
            for edge in edges[:5]:
                eid = edge.get('id', 'Unknown')
                lanes = edge.findall('lane')
                total_lanes += len(lanes)
                print(f"   - {eid}: {len(lanes)} lanes")
            
            if len(edges) > 5:
                print(f"   ... and {len(edges) - 5} more")
            
            print(f"\n   Total lanes in first 5 edges: {total_lanes}")
            
            # فحص إشارات المرور
            tl_logics = root.findall('tlLogic')
            print(f"\n🚦 Traffic Light Programs: {len(tl_logics)}")
            
            for tl_logic in tl_logics[:5]:
                tlid = tl_logic.get('id', 'Unknown')
                phases = tl_logic.findall('phase')
                print(f"   - {tlid}: {len(phases)} phases")
                
                # طباعة المراحل
                for i, phase in enumerate(phases[:3]):
                    duration = phase.get('duration', 'Unknown')
                    state = phase.get('state', 'Unknown')
                    print(f"       Phase {i}: {duration}s → {state}")
                
                if len(phases) > 3:
                    print(f"       ... and {len(phases) - 3} more phases")
            
            return True
        
        except Exception as e:
            self.issues.append(f"Error parsing {net_path}: {e}")
            print(f"❌ Error parsing: {e}")
            return False
    
    def check_routes_file(self, routes_path='routes.xml'):
        """فحص ملف المسارات"""
        
        print("\n" + "="*70)
        print(f"🚗 Analyzing {routes_path}")
        print("="*70)
        
        if not os.path.exists(routes_path):
            self.issues.append(f"Routes file not found: {routes_path}")
            print(f"❌ {routes_path} not found")
            return False
        
        print(f"✅ {routes_path} exists")
        
        try:
            tree = ET.parse(routes_path)
            root = tree.getroot()
            
            # فحص أنواع المركبات
            vtypes = root.findall('vType')
            print(f"\n🚙 Vehicle Types: {len(vtypes)}")
            
            ambulances = [v for v in vtypes 
                        if 'ambulance' in v.get('id', '').lower()]
            
            for vtype in vtypes:
                vid = vtype.get('id', 'Unknown')
                max_speed = vtype.get('maxSpeed', 'Unknown')
                length = vtype.get('length', 'Unknown')
                
                marker = "🚑" if 'ambulance' in vid.lower() else "🚗"
                print(f"   {marker} {vid}: speed={max_speed} m/s, length={length}m")
            
            # فحص المسارات
            routes = root.findall('route')
            print(f"\n📍 Routes: {len(routes)}")
            
            for route in routes[:5]:
                rid = route.get('id', 'Unknown')
                edges = route.get('edges', 'Unknown')
                print(f"   - {rid}: {edges}")
            
            if len(routes) > 5:
                print(f"   ... and {len(routes) - 5} more")
            
            # فحص التدفقات
            flows = root.findall('flow')
            print(f"\n🌊 Flows: {len(flows)}")
            
            ambulance_flows = [f for f in flows 
                             if 'ambulance' in f.get('type', '').lower()]
            
            print(f"   Total flows: {len(flows)}")
            print(f"   Ambulance flows: {len(ambulance_flows)}")
            
            for flow in flows[:5]:
                fid = flow.get('id', 'Unknown')
                ftype = flow.get('type', 'Unknown')
                begin = flow.get('begin', 'Unknown')
                end = flow.get('end', 'Unknown')
                
                marker = "🚑" if 'ambulance' in ftype.lower() else "🚗"
                print(f"   {marker} {fid} ({ftype}): {begin}s - {end}s")
            
            if len(flows) > 5:
                print(f"   ... and {len(flows) - 5} more")
            
            # تحذير إذا لم توجد مركبات إسعافية
            if not ambulance_flows and len([v for v in vtypes if 'ambulance' in v.get('id', '').lower()]) > 0:
                self.warnings.append("No ambulance flows defined in routes")
            
            return True
        
        except Exception as e:
            self.issues.append(f"Error parsing {routes_path}: {e}")
            print(f"❌ Error parsing: {e}")
            return False
    
    def check_python_modules(self):
        """فحص وحدات Python المطلوبة"""
        
        print("\n" + "="*70)
        print("🐍 Checking Python Modules")
        print("="*70)
        
        modules_to_check = {
            'traci': 'SUMO Traffic Control Interface',
            'xml.etree.ElementTree': 'XML Parser (built-in)',
            'json': 'JSON Support (built-in)',
        }
        
        for module_name, description in modules_to_check.items():
            try:
                __import__(module_name)
                print(f"✅ {module_name}")
                print(f"   └─ {description}")
            except ImportError:
                print(f"❌ {module_name}")
                print(f"   └─ {description}")
                if module_name == 'traci':
                    self.issues.append(f"Module '{module_name}' not installed. Install with: pip install traci")
    
    def check_sumo_binary(self):
        """فحص ملف SUMO التنفيذي"""
        
        print("\n" + "="*70)
        print("💾 Checking SUMO Binary")
        print("="*70)
        
        import subprocess
        
        for binary in ['sumo', 'sumo-gui']:
            try:
                result = subprocess.run([binary, '--version'], 
                                      capture_output=True, 
                                      text=True,
                                      timeout=5)
                
                if result.returncode == 0:
                    version_line = result.stdout.strip().split('\n')[0]
                    print(f"✅ {binary}")
                    print(f"   └─ {version_line}")
                else:
                    print(f"⚠️  {binary} found but error running")
            
            except FileNotFoundError:
                print(f"❌ {binary} not found in PATH")
            
            except Exception as e:
                print(f"⚠️  {binary}: {e}")
    
    def generate_report(self):
        """إنشاء تقرير شامل"""
        
        print("\n" + "="*70)
        print("📊 Diagnostic Report")
        print("="*70 + "\n")
        
        if self.issues:
            print(f"❌ CRITICAL ISSUES ({len(self.issues)}):")
            for i, issue in enumerate(self.issues, 1):
                print(f"   {i}. {issue}")
            print()
        
        if self.warnings:
            print(f"⚠️  WARNINGS ({len(self.warnings)}):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"   {i}. {warning}")
            print()
        
        if not self.issues and not self.warnings:
            print("✅ All checks passed!")
            print("\nYou can now run:")
            print("   python SUMO_TRAFFIC_INTEGRATION.py --mode gui")
            print("   python SUMO_TRAFFIC_INTEGRATION.py --mode headless")
            print()
        
        elif not self.issues:
            print("⚠️  Some warnings found, but system should work")
            print("\nTry running:")
            print("   python SUMO_TRAFFIC_INTEGRATION.py --mode headless")
            print()
        
        else:
            print("❌ Critical issues found. Fix them before running simulations")
            print()
        
        # الملخص
        print("="*70)
        print(f"Issues: {len(self.issues)} | Warnings: {len(self.warnings)}")
        print("="*70)


def main():
    """البرنامج الرئيسي"""
    
    print("\n" + "="*70)
    print("🔧 SUMO Diagnostic Tool")
    print("   Network & Simulation Analyzer")
    print("="*70)
    
    # إنشاء مثيل التشخيص
    diagnostics = SUMODiagnostics()
    
    # تشغيل الفحوصات
    diagnostics.check_config_file()
    diagnostics.check_network_file()
    diagnostics.check_routes_file()
    diagnostics.check_python_modules()
    diagnostics.check_sumo_binary()
    
    # طباعة التقرير
    diagnostics.generate_report()
    
    # العودة برمز الخروج المناسب
    return 0 if not diagnostics.issues else 1


if __name__ == '__main__':
    sys.exit(main())
