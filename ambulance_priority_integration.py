"""
🚦 Integration with Emergency Priority System
تكامل نظام التحكم بالإشارات مع نظام أولوية الإسعاف
"""

from real_traffic_light_controller import (
    RESTAPITrafficLightController,
    ModbusTrafficLightController,
    MultiSignalManager,
    SignalPhase
)
import json
import time
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class AmbulancePriorityIntegrator:
    """
    تكامل اكتشاف الإسعاف مع التحكم بالإشارات
    """
    
    def __init__(self, config_file: str = "traffic_light_config.json"):
        """
        المعاملات:
            config_file: ملف الإعدادات
        """
        self.config = self.load_config(config_file)
        self.controller = self.setup_controller()
        self.manager = MultiSignalManager(self.controller) if self.controller else None
        self.active_priorities: Dict[str, float] = {}  # signal_id -> timestamp
        self.priority_timeout = 60  # ثواني
    
    def load_config(self, config_file: str) -> dict:
        """تحميل إعدادات الإشارات"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"⚠️ Config file not found: {config_file}")
            return self.get_default_config()
    
    def get_default_config(self) -> dict:
        """الإعدادات الافتراضية"""
        return {
            "controller_type": "rest_api",  # أو "modbus"
            "rest_api": {
                "url": "http://localhost:8000/api",
                "api_key": "demo-key",
                "timeout": 5
            },
            "modbus": {
                "host": "192.168.1.100",
                "port": 502,
                "slave_id": 1
            },
            "signals": {
                "B0": {
                    "name": "North-South Junction",
                    "latitude": 48.2081,
                    "longitude": 16.3738,
                    "priority_duration": 30
                },
                "B1": {
                    "name": "East-West Junction",
                    "latitude": 48.2090,
                    "longitude": 16.3745,
                    "priority_duration": 30
                },
                "A0": {
                    "name": "Corner Junction 1",
                    "latitude": 48.2070,
                    "longitude": 16.3730,
                    "priority_duration": 30
                },
                "A1": {
                    "name": "Corner Junction 2",
                    "latitude": 48.2100,
                    "longitude": 16.3750,
                    "priority_duration": 30
                }
            }
        }
    
    def setup_controller(self):
        """إعداد المتحكم بناءً على نوع الإشارات"""
        controller_type = self.config.get("controller_type", "rest_api")
        
        if controller_type == "rest_api":
            rest_config = self.config.get("rest_api", {})
            return RESTAPITrafficLightController(
                api_url=rest_config.get("url", "http://localhost:8000/api"),
                api_key=rest_config.get("api_key")
            )
        
        elif controller_type == "modbus":
            modbus_config = self.config.get("modbus", {})
            return ModbusTrafficLightController(
                host=modbus_config.get("host", "localhost"),
                port=modbus_config.get("port", 502),
                slave_id=modbus_config.get("slave_id", 1)
            )
        
        else:
            logger.error(f"❌ Unknown controller type: {controller_type}")
            return None
    
    def initialize(self) -> bool:
        """تهيئة النظام"""
        if not self.manager:
            logger.error("❌ No controller available")
            return False
        
        signal_ids = list(self.config.get("signals", {}).keys())
        
        if not signal_ids:
            logger.error("❌ No signals configured")
            return False
        
        if self.manager.initialize(signal_ids):
            logger.info(f"✅ System initialized with {len(signal_ids)} signals")
            return True
        
        logger.error("❌ Failed to initialize signals")
        return False
    
    def detect_ambulance(
        self,
        ambulance_id: str,
        distance_to_signal: float,
        signal_id: str,
        speed: float,
        lookahead_distance: float = 200.0
    ) -> bool:
        """
        كشف سيارة إسعاف بالقرب من إشارة
        
        المعاملات:
            ambulance_id: رقم الإسعاف
            distance_to_signal: المسافة للإشارة (متر)
            signal_id: رقم الإشارة
            speed: سرعة الإسعاف (م/ث)
            lookahead_distance: مسافة الكشف المسبق
        
        العودة:
            True إذا تم تفعيل الأولوية
        """
        
        # تحقق من أن الإسعاف قريب بما يكفي
        if distance_to_signal > lookahead_distance:
            logger.debug(f"🚑 Ambulance {ambulance_id} too far ({distance_to_signal}m)")
            return False
        
        # تحقق من وجود أولوية نشطة بالفعل
        if signal_id in self.active_priorities:
            age = time.time() - self.active_priorities[signal_id]
            
            # إذا انتهت الأولوية، أزلها
            if age > self.priority_timeout:
                logger.info(f"🟢 Priority timeout for {signal_id}")
                self.deactivate_priority(signal_id)
            else:
                # الأولوية لا تزال نشطة
                logger.debug(f"🟡 Priority already active for {signal_id}")
                return True
        
        # فعّل الأولوية
        return self.activate_priority(ambulance_id, signal_id)
    
    def activate_priority(self, ambulance_id: str, signal_id: str) -> bool:
        """تفعيل الأولوية للإسعاف"""
        
        if not self.manager or signal_id not in self.config.get("signals", {}):
            logger.error(f"❌ Invalid signal: {signal_id}")
            return False
        
        signal_config = self.config["signals"][signal_id]
        priority_duration = signal_config.get("priority_duration", 30)
        
        # تعيين الأولوية
        if self.manager.set_priority(signal_id, priority_duration):
            self.active_priorities[signal_id] = time.time()
            logger.info(
                f"🟡 PRIORITY ACTIVATED:"
                f" Ambulance {ambulance_id} → Signal {signal_id}"
                f" ({signal_config.get('name', 'Unknown')})"
                f" for {priority_duration}s"
            )
            return True
        
        logger.error(f"❌ Failed to activate priority for {signal_id}")
        return False
    
    def deactivate_priority(self, signal_id: str) -> bool:
        """إلغاء الأولوية"""
        
        if not self.manager:
            return False
        
        if self.manager.clear_priority(signal_id):
            self.active_priorities.pop(signal_id, None)
            logger.info(f"🟢 Priority cleared for signal {signal_id}")
            return True
        
        return False
    
    def process_ambulance_detection(self, ambulance_data: dict) -> bool:
        """
        معالجة بيانات الإسعاف المكتشفة
        
        تنسيق البيانات:
        {
            "id": "ambulance_001",
            "distance_to_nearest_signal": 120,
            "nearest_signal_id": "B1",
            "speed": 15.5,
            "location": "Lane A1B1"
        }
        """
        
        return self.detect_ambulance(
            ambulance_id=ambulance_data.get("id"),
            distance_to_signal=ambulance_data.get("distance_to_nearest_signal", 999),
            signal_id=ambulance_data.get("nearest_signal_id"),
            speed=ambulance_data.get("speed", 0)
        )
    
    def cleanup_expired_priorities(self):
        """تنظيف الأولويات المنتهية"""
        current_time = time.time()
        expired = [
            signal_id
            for signal_id, timestamp in self.active_priorities.items()
            if (current_time - timestamp) > self.priority_timeout
        ]
        
        for signal_id in expired:
            logger.info(f"⏰ Priority timeout: {signal_id}")
            self.deactivate_priority(signal_id)
    
    def get_system_status(self) -> dict:
        """الحصول على حالة النظام"""
        
        if not self.manager:
            return {"status": "error", "message": "No controller"}
        
        statuses = self.manager.get_all_statuses()
        
        return {
            "status": "running",
            "controller_type": self.config.get("controller_type"),
            "active_signals": len(statuses),
            "signals": {
                signal_id: {
                    "phase": status.current_phase.name,
                    "time_remaining": status.time_remaining,
                    "priority": signal_id in self.active_priorities
                }
                for signal_id, status in statuses.items()
            },
            "active_priorities": list(self.active_priorities.keys())
        }
    
    def shutdown(self):
        """إغلاق النظام"""
        if self.manager:
            logger.info("🛑 Shutting down system...")
            self.manager.shutdown()
            logger.info("✅ System shutdown complete")


# ==================== مثال الاستخدام ====================

def main():
    """مثال الاستخدام المتكامل"""
    
    print("\n" + "="*70)
    print("🚦 Ambulance Priority Integration System")
    print("="*70)
    
    # إنشاء النظام
    integrator = AmbulancePriorityIntegrator()
    
    # تهيئة
    if not integrator.initialize():
        print("❌ Initialization failed")
        return
    
    print("\n✅ System ready")
    
    # محاكاة: سيارات إسعاف تقترب من الإشارات
    ambulances = [
        {
            "id": "ambulance_001",
            "distance_to_nearest_signal": 150,
            "nearest_signal_id": "B1",
            "speed": 15.5,
            "location": "Lane A1B1"
        },
        {
            "id": "ambulance_002",
            "distance_to_nearest_signal": 80,
            "nearest_signal_id": "B0",
            "speed": 12.3,
            "location": "Lane top1B1"
        }
    ]
    
    print("\n🚑 Processing ambulance detections:")
    for amb in ambulances:
        print(f"\n  Ambulance {amb['id']}:")
        print(f"    Location: {amb['location']}")
        print(f"    Distance: {amb['distance_to_nearest_signal']}m")
        print(f"    Speed: {amb['speed']} m/s")
        
        if integrator.process_ambulance_detection(amb):
            print(f"    ✅ Priority activated!")
        else:
            print(f"    ⚠️ Could not activate priority")
    
    # عرض حالة النظام
    print("\n\n📊 System Status:")
    status = integrator.get_system_status()
    print(json.dumps(status, indent=2))
    
    # تنظيف
    print("\n✅ Test complete")
    integrator.shutdown()


if __name__ == "__main__":
    main()
