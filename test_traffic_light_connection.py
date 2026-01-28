"""
🧪 Test Traffic Light Connection
اختبار الاتصال بنظام الإشارات المرورية
"""

import json
import sys
import time
from typing import Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficLightConnectionTester:
    """اختبار الاتصال بأنظمة الإشارات"""
    
    def __init__(self, config_file: str = "traffic_light_config.json"):
        """تحميل الإعدادات"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            logger.error(f"❌ Config file not found: {config_file}")
            sys.exit(1)
    
    def test_rest_api(self) -> Tuple[bool, str]:
        """اختبر اتصال REST API"""
        print("\n" + "="*70)
        print("🌐 Testing REST API Connection")
        print("="*70)
        
        try:
            import requests
        except ImportError:
            logger.error("❌ requests library not installed")
            logger.info("   Install: pip install requests")
            return False, "requests library missing"
        
        rest_config = self.config.get("rest_api", {})
        api_url = rest_config.get("url")
        api_key = rest_config.get("api_key")
        timeout = rest_config.get("timeout", 5)
        
        if not api_url:
            return False, "No API URL configured"
        
        print(f"\n📍 Target: {api_url}")
        print(f"🔑 API Key: {'[CONFIGURED]' if api_key else '[NOT SET]'}")
        print(f"⏱️  Timeout: {timeout}s")
        
        try:
            # Test basic connectivity
            print("\n1️⃣  Testing basic connectivity...")
            response = requests.get(
                api_url,
                headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
                timeout=timeout
            )
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                print("   ✅ Server is responding")
            elif response.status_code == 401:
                print("   ⚠️  Authentication failed - check API key")
                return False, "Invalid API key"
            elif response.status_code == 404:
                print("   ⚠️  Endpoint not found")
                return False, "Invalid API URL"
            else:
                print(f"   ⚠️  Unexpected status code")
                return False, f"Status {response.status_code}"
            
            # Try to get signals
            print("\n2️⃣  Fetching available signals...")
            try:
                signals_response = requests.get(
                    f"{api_url}/signals",
                    headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
                    timeout=timeout
                )
                
                if signals_response.status_code == 200:
                    signals = signals_response.json()
                    print(f"   ✅ Found {len(signals)} signals")
                    for signal in signals[:3]:
                        print(f"      - {signal.get('id', 'unknown')}: {signal.get('name', 'N/A')}")
                else:
                    print(f"   ⚠️  Could not fetch signals (status {signals_response.status_code})")
            
            except Exception as e:
                print(f"   ⚠️  Error fetching signals: {e}")
            
            # Test priority endpoint
            print("\n3️⃣  Testing priority endpoint...")
            try:
                test_payload = {
                    "signal_id": "test",
                    "duration": 30,
                    "type": "test"
                }
                
                priority_response = requests.post(
                    f"{api_url}/priority",
                    json=test_payload,
                    headers={"Authorization": f"Bearer {api_key}"} if api_key else {},
                    timeout=timeout
                )
                
                if priority_response.status_code in [200, 201, 202]:
                    print("   ✅ Priority endpoint is accessible")
                elif priority_response.status_code == 404:
                    print("   ⚠️  Priority endpoint not found")
                    print("      (May need to adjust endpoint path)")
                else:
                    print(f"   ℹ️  Status {priority_response.status_code}")
            
            except Exception as e:
                print(f"   ⚠️  Error testing priority: {e}")
            
            print("\n✅ REST API connection test completed")
            return True, "REST API connection OK"
            
        except requests.exceptions.ConnectionError:
            print("   ❌ Connection refused - server not reachable")
            return False, "Connection refused"
        
        except requests.exceptions.Timeout:
            print("   ❌ Request timeout - server too slow")
            return False, "Timeout"
        
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False, str(e)
    
    def test_modbus(self) -> Tuple[bool, str]:
        """اختبر اتصال Modbus TCP"""
        print("\n" + "="*70)
        print("📡 Testing Modbus TCP Connection")
        print("="*70)
        
        try:
            from pymodbus.client import ModbusTcpClient
        except ImportError:
            logger.error("❌ pymodbus library not installed")
            logger.info("   Install: pip install pymodbus")
            return False, "pymodbus library missing"
        
        modbus_config = self.config.get("modbus", {})
        host = modbus_config.get("host")
        port = modbus_config.get("port", 502)
        slave_id = modbus_config.get("slave_id", 1)
        timeout = modbus_config.get("timeout", 5)
        
        if not host:
            return False, "No Modbus host configured"
        
        print(f"\n📍 Target: {host}:{port}")
        print(f"🔧 Slave ID: {slave_id}")
        print(f"⏱️  Timeout: {timeout}s")
        
        client = ModbusTcpClient(
            host=host,
            port=port,
            timeout=timeout
        )
        
        try:
            # Test connection
            print("\n1️⃣  Connecting to Modbus server...")
            if client.connect():
                print("   ✅ Connected successfully")
            else:
                print("   ❌ Connection failed")
                return False, "Modbus connection failed"
            
            # Test reading registers
            print("\n2️⃣  Reading signal status registers...")
            try:
                # Read phase registers for first 4 signals
                for i, register in enumerate([100, 101, 102, 103]):
                    result = client.read_holding_registers(
                        register, 1, slave=slave_id
                    )
                    
                    if result.isError():
                        print(f"   ⚠️  Register {register}: Error reading")
                    else:
                        phase = result.registers[0]
                        print(f"   ✅ Register {register}: Phase {phase}")
                
            except Exception as e:
                print(f"   ⚠️  Error reading registers: {e}")
            
            # Test writing (optional)
            print("\n3️⃣  Testing write capability...")
            try:
                # Write a test value to register 200 (status)
                result = client.write_register(200, 1, slave=slave_id)
                
                if result.isError():
                    print("   ⚠️  Cannot write to registers (read-only?)")
                else:
                    print("   ✅ Write capability verified")
                
            except Exception as e:
                print(f"   ⚠️  Error testing write: {e}")
            
            print("\n✅ Modbus connection test completed")
            return True, "Modbus connection OK"
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False, str(e)
        
        finally:
            client.close()
    
    def test_selected_controller(self) -> bool:
        """اختبر المتحكم المختار"""
        controller_type = self.config.get("controller_type", "rest_api")
        
        print("\n" + "🚦 "*35)
        print("TRAFFIC LIGHT SYSTEM CONNECTION TEST")
        print(f"Selected Controller: {controller_type.upper()}")
        print("🚦 "*35)
        
        if controller_type == "rest_api":
            success, message = self.test_rest_api()
        elif controller_type == "modbus":
            success, message = self.test_modbus()
        else:
            print(f"❌ Unknown controller type: {controller_type}")
            return False
        
        print("\n" + "="*70)
        print("📊 TEST SUMMARY")
        print("="*70)
        print(f"Controller: {controller_type}")
        print(f"Result: {'✅ SUCCESS' if success else '❌ FAILED'}")
        print(f"Message: {message}")
        
        if success:
            print("\n✅ System is ready for deployment!")
            print("\nNext steps:")
            print("1. Configure all signals in traffic_light_config.json")
            print("2. Run: python ambulance_priority_integration.py")
            print("3. Monitor with dashboard at http://localhost:8080")
        else:
            print("\n❌ Fix the connection before proceeding")
            print("\nDebug steps:")
            print("1. Check configuration in traffic_light_config.json")
            print("2. Verify server is running and accessible")
            print("3. Check network connectivity")
            print("4. Check firewall settings")
        
        return success
    
    def test_signals_configured(self) -> bool:
        """تحقق من أن الإشارات مكونة بشكل صحيح"""
        print("\n" + "="*70)
        print("🔍 Checking Signal Configuration")
        print("="*70)
        
        signals = self.config.get("signals", {})
        
        if not signals:
            print("❌ No signals configured")
            return False
        
        print(f"\n✅ Found {len(signals)} signals configured:\n")
        
        all_valid = True
        for signal_id, signal_config in signals.items():
            print(f"📍 {signal_id}:")
            
            # Check required fields
            required_fields = ["name", "latitude", "longitude", "priority_duration"]
            
            for field in required_fields:
                if field in signal_config:
                    value = signal_config[field]
                    print(f"   ✅ {field}: {value}")
                else:
                    print(f"   ❌ {field}: MISSING")
                    all_valid = False
            
            # Check Modbus registers if Modbus is selected
            if self.config.get("controller_type") == "modbus":
                modbus_regs = signal_config.get("modbus_registers", {})
                if not modbus_regs.get("phase_register"):
                    print(f"   ⚠️  Modbus: phase_register missing")
            
            print()
        
        return all_valid
    
    def run_all_tests(self) -> bool:
        """تشغيل جميع الاختبارات"""
        print("\n🧪 Running all connection tests...\n")
        
        # Test configuration
        config_ok = self.test_signals_configured()
        
        # Test controller
        controller_ok = self.test_selected_controller()
        
        # Final summary
        print("\n" + "="*70)
        print("🎯 OVERALL TEST RESULT")
        print("="*70)
        
        if config_ok and controller_ok:
            print("✅ All tests PASSED")
            print("🚀 System is ready for deployment")
            return True
        else:
            print("❌ Some tests FAILED")
            print("📋 Please fix the issues above and rerun the test")
            return False


def main():
    """مراقب الاتصال الرئيسي"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test traffic light connections")
    parser.add_argument(
        "--config",
        default="traffic_light_config.json",
        help="Path to configuration file"
    )
    parser.add_argument(
        "--api",
        action="store_true",
        help="Test only REST API"
    )
    parser.add_argument(
        "--modbus",
        action="store_true",
        help="Test only Modbus"
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Run tests repeatedly every 60 seconds"
    )
    
    args = parser.parse_args()
    
    tester = TrafficLightConnectionTester(args.config)
    
    if args.watch:
        print("🔄 Watching connection status (press Ctrl+C to stop)...\n")
        iteration = 1
        
        try:
            while True:
                print(f"\n🕐 Test Iteration #{iteration}")
                print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
                print()
                
                if args.api:
                    tester.test_rest_api()
                elif args.modbus:
                    tester.test_modbus()
                else:
                    tester.run_all_tests()
                
                print(f"\n⏳ Waiting 60 seconds before next test...")
                time.sleep(60)
                iteration += 1
        
        except KeyboardInterrupt:
            print("\n\n👋 Monitoring stopped")
    
    else:
        # Single test run
        if args.api:
            tester.test_rest_api()
        elif args.modbus:
            tester.test_modbus()
        else:
            success = tester.run_all_tests()
            sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
