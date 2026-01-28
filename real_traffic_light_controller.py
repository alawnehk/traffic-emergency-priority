"""
🚦 Real Traffic Light Controller
تحكم بالإشارات المرورية الحقيقية عبر API أو Modbus

Author: Traffic Management System
Date: 2026-01-28
"""

import requests
import time
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import logging

# إعداد السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ==================== تعريفات الحالات ====================

class SignalPhase(Enum):
    """مراحل الإشارة المرورية"""
    RED = 0
    YELLOW = 1
    GREEN = 2
    OFF = 3


class SignalState(Enum):
    """حالات الإشارة"""
    NORMAL = "normal"
    PRIORITY = "priority"
    MANUAL = "manual"
    EMERGENCY = "emergency"
    OFFLINE = "offline"


@dataclass
class TrafficSignal:
    """بيانات الإشارة المرورية"""
    signal_id: str
    location: str
    latitude: float
    longitude: float
    current_phase: SignalPhase
    time_remaining: int  # بالثواني
    total_duration: int
    state: SignalState


# ==================== الفئة الأساسية ====================

class TrafficLightController(ABC):
    """
    فئة أساسية للتحكم بالإشارات المرورية
    يمكن توسيعها لأنظمة مختلفة
    """
    
    def __init__(self, name: str):
        self.name = name
        self.connected = False
        self.last_response_time = 0
        self.timeout = 5
        self.retry_count = 3
    
    @abstractmethod
    def connect(self) -> bool:
        """الاتصال بنظام الإشارات"""
        pass
    
    @abstractmethod
    def disconnect(self) -> bool:
        """قطع الاتصال"""
        pass
    
    @abstractmethod
    def get_signal_status(self, signal_id: str) -> Optional[TrafficSignal]:
        """الحصول على حالة الإشارة"""
        pass
    
    @abstractmethod
    def set_phase(self, signal_id: str, phase: SignalPhase, duration: int) -> bool:
        """تغيير مرحلة الإشارة"""
        pass
    
    @abstractmethod
    def enable_priority(self, signal_id: str) -> bool:
        """تفعيل وضع الأولوية"""
        pass
    
    @abstractmethod
    def disable_priority(self, signal_id: str) -> bool:
        """إلغاء وضع الأولوية"""
        pass


# ==================== التحكم عبر REST API ====================

class RESTAPITrafficLightController(TrafficLightController):
    """
    تحكم بالإشارات عبر REST API
    مثالي للأنظمة الحديثة والسحابية
    """
    
    def __init__(self, api_url: str, api_key: str = None):
        super().__init__("REST API Controller")
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        self.session = None
        self.headers = {
            "Content-Type": "application/json",
        }
        if api_key:
            self.headers["Authorization"] = f"Bearer {api_key}"
    
    def connect(self) -> bool:
        """الاتصال بـ API"""
        try:
            self.session = requests.Session()
            self.session.headers.update(self.headers)
            
            # اختبر الاتصال
            response = self.session.get(
                f"{self.api_url}/health",
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                self.connected = True
                logger.info(f"✅ {self.name} connected successfully")
                return True
            else:
                logger.error(f"❌ API returned status {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to connect: {e}")
            return False
    
    def disconnect(self) -> bool:
        """قطع الاتصال"""
        if self.session:
            self.session.close()
        self.connected = False
        logger.info(f"🔌 {self.name} disconnected")
        return True
    
    def get_signal_status(self, signal_id: str) -> Optional[TrafficSignal]:
        """الحصول على حالة الإشارة"""
        if not self.connected:
            logger.error("❌ Not connected to API")
            return None
        
        try:
            response = self.session.get(
                f"{self.api_url}/signals/{signal_id}",
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                self.last_response_time = time.time()
                
                return TrafficSignal(
                    signal_id=data.get('id'),
                    location=data.get('location'),
                    latitude=data.get('latitude'),
                    longitude=data.get('longitude'),
                    current_phase=SignalPhase(data.get('phase', 0)),
                    time_remaining=data.get('time_remaining', 0),
                    total_duration=data.get('total_duration', 0),
                    state=SignalState(data.get('state', 'normal'))
                )
            else:
                logger.error(f"❌ Status code: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting signal status: {e}")
            return None
    
    def set_phase(self, signal_id: str, phase: SignalPhase, duration: int) -> bool:
        """تغيير مرحلة الإشارة"""
        if not self.connected:
            logger.error("❌ Not connected to API")
            return False
        
        payload = {
            "phase": phase.value,
            "duration": duration,
            "priority": False
        }
        
        try:
            response = self.session.post(
                f"{self.api_url}/signals/{signal_id}/phase",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"✅ Signal {signal_id}: Phase {phase.name} set for {duration}s")
                self.last_response_time = time.time()
                return True
            else:
                logger.error(f"❌ Failed to set phase: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error setting phase: {e}")
            return False
    
    def enable_priority(self, signal_id: str) -> bool:
        """تفعيل وضع الأولوية"""
        if not self.connected:
            return False
        
        payload = {
            "priority": True,
            "duration": 30
        }
        
        try:
            response = self.session.post(
                f"{self.api_url}/signals/{signal_id}/priority",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"🟡 Priority ENABLED for signal {signal_id}")
                return True
            else:
                logger.error(f"❌ Failed to enable priority")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error enabling priority: {e}")
            return False
    
    def disable_priority(self, signal_id: str) -> bool:
        """إلغاء وضع الأولوية"""
        if not self.connected:
            return False
        
        payload = {"priority": False}
        
        try:
            response = self.session.post(
                f"{self.api_url}/signals/{signal_id}/priority",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"🟢 Priority DISABLED for signal {signal_id}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"❌ Error disabling priority: {e}")
            return False


# ==================== التحكم عبر Modbus ====================

class ModbusTrafficLightController(TrafficLightController):
    """
    تحكم بالإشارات عبر بروتوكول Modbus
    مناسب للأنظمة القديمة والصناعية
    """
    
    def __init__(self, host: str, port: int = 502, slave_id: int = 1):
        super().__init__("Modbus Controller")
        self.host = host
        self.port = port
        self.slave_id = slave_id
        self.client = None
        
        try:
            from pymodbus.client import ModbusTcpClient
            self.ModbusTcpClient = ModbusTcpClient
        except ImportError:
            logger.warning("⚠️ pymodbus not installed. Install with: pip install pymodbus")
            self.ModbusTcpClient = None
    
    def connect(self) -> bool:
        """الاتصال بـ Modbus"""
        if not self.ModbusTcpClient:
            logger.error("❌ pymodbus not installed")
            return False
        
        try:
            self.client = self.ModbusTcpClient(
                host=self.host,
                port=self.port
            )
            
            if self.client.connect():
                self.connected = True
                logger.info(f"✅ Modbus connected to {self.host}:{self.port}")
                return True
            else:
                logger.error("❌ Failed to connect to Modbus")
                return False
                
        except Exception as e:
            logger.error(f"❌ Modbus connection error: {e}")
            return False
    
    def disconnect(self) -> bool:
        """قطع الاتصال"""
        if self.client:
            self.client.close()
        self.connected = False
        logger.info("🔌 Modbus disconnected")
        return True
    
    def get_signal_status(self, signal_id: str) -> Optional[TrafficSignal]:
        """الحصول على حالة الإشارة"""
        if not self.connected or not self.client:
            return None
        
        try:
            # اقرأ السجلات من Modbus
            # الافتراض: signal_id هو رقم العنوان
            address = int(signal_id)
            
            result = self.client.read_holding_registers(
                address=address,
                count=5,
                slave=self.slave_id
            )
            
            if result.isError():
                logger.error(f"❌ Modbus read error for {signal_id}")
                return None
            
            registers = result.registers
            
            return TrafficSignal(
                signal_id=signal_id,
                location=f"Modbus Address {address}",
                latitude=0.0,
                longitude=0.0,
                current_phase=SignalPhase(registers[0] % 3),
                time_remaining=registers[1],
                total_duration=registers[2],
                state=SignalState.NORMAL
            )
            
        except Exception as e:
            logger.error(f"❌ Error reading Modbus: {e}")
            return None
    
    def set_phase(self, signal_id: str, phase: SignalPhase, duration: int) -> bool:
        """تغيير مرحلة الإشارة"""
        if not self.connected or not self.client:
            return False
        
        try:
            address = int(signal_id)
            
            # اكتب القيم
            self.client.write_registers(
                address=address,
                values=[phase.value, duration],
                slave=self.slave_id
            )
            
            logger.info(f"✅ Modbus: Set {signal_id} to {phase.name} for {duration}s")
            return True
            
        except Exception as e:
            logger.error(f"❌ Modbus write error: {e}")
            return False
    
    def enable_priority(self, signal_id: str) -> bool:
        """تفعيل الأولوية"""
        # في Modbus، يمكن استخدام flag bit
        if not self.connected:
            return False
        
        try:
            address = int(signal_id)
            # اكتب 1 في flag الأولوية
            self.client.write_registers(
                address=address + 100,  # عنوان منفصل للأولوية
                values=[1],
                slave=self.slave_id
            )
            logger.info(f"🟡 Modbus: Priority enabled for {signal_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Modbus priority error: {e}")
            return False
    
    def disable_priority(self, signal_id: str) -> bool:
        """إلغاء الأولوية"""
        if not self.connected:
            return False
        
        try:
            address = int(signal_id)
            self.client.write_registers(
                address=address + 100,
                values=[0],
                slave=self.slave_id
            )
            logger.info(f"🟢 Modbus: Priority disabled for {signal_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Modbus priority error: {e}")
            return False


# ==================== مدير متعدد الإشارات ====================

class MultiSignalManager:
    """
    إدارة عدة إشارات بكفاءة
    """
    
    def __init__(self, controller: TrafficLightController):
        self.controller = controller
        self.signals: Dict[str, TrafficSignal] = {}
        self.priority_signals = set()
    
    def initialize(self, signal_ids: List[str]) -> bool:
        """تهيئة الإشارات"""
        if not self.controller.connect():
            logger.error("❌ Failed to connect controller")
            return False
        
        logger.info(f"📍 Initializing {len(signal_ids)} signals...")
        
        for signal_id in signal_ids:
            status = self.controller.get_signal_status(signal_id)
            if status:
                self.signals[signal_id] = status
                logger.info(f"✅ Signal {signal_id} initialized")
            else:
                logger.warning(f"⚠️ Signal {signal_id} not responding")
        
        return len(self.signals) > 0
    
    def set_priority(self, signal_id: str, priority_duration: int = 30) -> bool:
        """تعيين أولوية لإشارة"""
        if signal_id not in self.signals:
            logger.error(f"❌ Signal {signal_id} not found")
            return False
        
        # أولاً، أوقف الأولويات الأخرى
        for other_id in self.priority_signals:
            if other_id != signal_id:
                self.controller.disable_priority(other_id)
        
        # عيّن الأولوية الجديدة
        if self.controller.enable_priority(signal_id):
            self.priority_signals.add(signal_id)
            return True
        
        return False
    
    def clear_priority(self, signal_id: str) -> bool:
        """إزالة الأولوية"""
        if self.controller.disable_priority(signal_id):
            self.priority_signals.discard(signal_id)
            return True
        return False
    
    def set_normal_operation(self):
        """العودة للعملية الطبيعية"""
        for signal_id in list(self.priority_signals):
            self.clear_priority(signal_id)
    
    def get_all_statuses(self) -> Dict[str, TrafficSignal]:
        """الحصول على حالة جميع الإشارات"""
        updated = {}
        for signal_id in self.signals:
            status = self.controller.get_signal_status(signal_id)
            if status:
                updated[signal_id] = status
        
        self.signals = updated
        return updated
    
    def shutdown(self):
        """إغلاق الاتصال"""
        self.set_normal_operation()
        self.controller.disconnect()


# ==================== أمثلة الاستخدام ====================

def example_rest_api():
    """مثال: استخدام REST API"""
    
    print("\n" + "="*70)
    print("🌐 Example: REST API Controller")
    print("="*70)
    
    # إنشاء المتحكم
    controller = RESTAPITrafficLightController(
        api_url="http://traffic-api.city.gov/api",
        api_key="your-api-key-here"
    )
    
    # الاتصال
    if not controller.connect():
        print("❌ Failed to connect")
        return
    
    # الحصول على الحالة
    status = controller.get_signal_status("B1")
    if status:
        print(f"✅ Signal B1 Status:")
        print(f"   Phase: {status.current_phase.name}")
        print(f"   Time Remaining: {status.time_remaining}s")
        print(f"   State: {status.state.value}")
    
    # تعيين أولوية
    print("\n🟡 Setting priority...")
    controller.enable_priority("B1")
    
    # تغيير المرحلة
    print("🟢 Changing to GREEN phase...")
    controller.set_phase("B1", SignalPhase.GREEN, 30)
    
    time.sleep(2)
    
    # إزالة الأولوية
    print("🔴 Removing priority...")
    controller.disable_priority("B1")
    
    # قطع الاتصال
    controller.disconnect()


def example_multi_signal():
    """مثال: إدارة عدة إشارات"""
    
    print("\n" + "="*70)
    print("🚦 Example: Multi-Signal Manager")
    print("="*70)
    
    # إنشاء المتحكم والمدير
    controller = RESTAPITrafficLightController(
        api_url="http://localhost:8000/api"
    )
    
    manager = MultiSignalManager(controller)
    
    # تهيئة الإشارات
    signal_ids = ["B0", "B1", "A0", "A1"]
    if not manager.initialize(signal_ids):
        print("❌ Failed to initialize signals")
        return
    
    print("\n✅ All signals initialized")
    
    # عرض حالة جميع الإشارات
    print("\n📊 Current Status of All Signals:")
    statuses = manager.get_all_statuses()
    for signal_id, status in statuses.items():
        print(f"   {signal_id}: Phase={status.current_phase.name}, "
              f"Time={status.time_remaining}s")
    
    # محاكاة: سيارة إسعاف قريبة من B1
    print("\n🚑 Ambulance detected near B1...")
    print("   Setting priority for 30 seconds")
    manager.set_priority("B1", priority_duration=30)
    
    # انتظر قليلاً
    print("   Waiting 5 seconds...")
    for i in range(5):
        time.sleep(1)
        print(f"   ⏳ {i+1}s...")
    
    # إزالة الأولوية
    print("\n✅ Ambulance passed")
    print("   Clearing priority")
    manager.clear_priority("B1")
    
    # إعادة التشغيل الطبيعي
    print("   Resuming normal operation")
    manager.shutdown()


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚦 Real Traffic Light Control System")
    print("="*70)
    
    # يمكن تشغيل أحد الأمثلة
    # example_rest_api()
    # example_multi_signal()
    
    print("\n📖 Usage:")
    print("   1. RESTAPITrafficLightController - للأنظمة الحديثة")
    print("   2. ModbusTrafficLightController - للأنظمة القديمة")
    print("   3. MultiSignalManager - لإدارة عدة إشارات")
    print("\n💡 Uncomment examples at bottom to test")
