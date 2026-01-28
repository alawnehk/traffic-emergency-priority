#!/usr/bin/env python3
"""
MVP Launcher - Complete Emergency Priority System in One Click
================================================================================
Launches the complete system:
1. GPS API Server (port 5000)
2. Mock Ambulance App (scenario runner)
3. Emergency Priority System (real-time detection)

Usage:
    python mvp_launcher.py                    # Interactive menu
    python mvp_launcher.py accident           # Auto-run accident scenario
    python mvp_launcher.py multiple rush      # Run multiple scenarios
"""

import subprocess
import time
import sys
import os
from pathlib import Path

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header():
    """Print MVP header"""
    print(f"""
{Colors.BOLD}{Colors.GREEN}
╔════════════════════════════════════════════════════════════════╗
║  EMERGENCY VEHICLE PRIORITY SYSTEM - MVP                       ║
║  Complete Real-Time Ambulance Response Simulator              ║
╚════════════════════════════════════════════════════════════════╝
{Colors.ENDC}
    """)

def print_menu():
    """Print interactive menu"""
    print(f"\n{Colors.CYAN}Available Scenarios:{Colors.ENDC}")
    print("  1. accident      - Single traffic accident response")
    print("  2. multiple      - Three rapid emergency calls")
    print("  3. rush          - Rush hour with 5 simultaneous calls")
    print("  4. major         - Major incident with 4 ambulances")
    print("  5. night         - Quiet night shift with sparse calls")
    print("  6. transfer      - Hospital transfers")
    print("  0. quit          - Exit system")
    print()

def launch_api_server():
    """Launch API server in background"""
    print(f"{Colors.YELLOW}[1/3] Starting API Server...{Colors.ENDC}")
    try:
        process = subprocess.Popen(
            [sys.executable, "gps_api_server.py"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(2)  # Give server time to start
        print(f"{Colors.GREEN}✅ API Server running on http://localhost:5000{Colors.ENDC}")
        return process
    except Exception as e:
        print(f"{Colors.RED}❌ Failed to start API server: {e}{Colors.ENDC}")
        return None

def launch_priority_system():
    """Launch priority system in new window"""
    print(f"{Colors.YELLOW}[3/3] Starting Priority System...{Colors.ENDC}")
    try:
        # Detect OS and open appropriate terminal
        if sys.platform == "win32":
            # Use CREATE_NEW_CONSOLE flag properly (0x00000010 on Windows)
            CREATE_NEW_CONSOLE = 0x00000010
            subprocess.Popen(
                ["powershell", "-NoExit", "-Command", 
                 f"cd {os.getcwd()}; {sys.executable} emergency_priority_api_mode.py"],
                creationflags=CREATE_NEW_CONSOLE
            )
        else:
            subprocess.Popen(
                ["xterm", "-e", f"{sys.executable} emergency_priority_api_mode.py"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        print(f"{Colors.GREEN}✅ Priority System started in new terminal{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.RED}❌ Failed to start priority system: {e}{Colors.ENDC}")

def launch_scenario(scenario: str):
    """Launch ambulance scenario"""
    print(f"{Colors.YELLOW}[2/3] Starting Scenario: {scenario}...{Colors.ENDC}")
    try:
        # Run scenario in current terminal
        subprocess.call([sys.executable, "emergency_scenarios.py", scenario])
        print(f"{Colors.GREEN}✅ Scenario completed{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.RED}❌ Failed to run scenario: {e}{Colors.ENDC}")

def main():
    """Main MVP launcher"""
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    print_header()
    
    # Check if scenario provided as argument
    if len(sys.argv) > 1:
        scenario = sys.argv[1]
        print(f"{Colors.CYAN}Launching scenario: {scenario}{Colors.ENDC}")
        
        # Start API server
        api_process = launch_api_server()
        if not api_process:
            return
        
        # Launch priority system in new window
        launch_priority_system()
        time.sleep(1)
        
        # Run scenario
        launch_scenario(scenario)
        
        # Cleanup
        try:
            api_process.terminate()
            api_process.wait(timeout=5)
        except:
            api_process.kill()
        
        print(f"\n{Colors.GREEN}✅ MVP Complete!{Colors.ENDC}")
        return
    
    # Interactive mode
    print_menu()
    
    # Start API server once
    api_process = launch_api_server()
    if not api_process:
        print(f"{Colors.RED}Cannot proceed without API server{Colors.ENDC}")
        return
    
    # Launch priority system
    launch_priority_system()
    time.sleep(2)
    
    # Interactive scenario selection
    while True:
        choice = input(f"\n{Colors.CYAN}Select scenario (0-6): {Colors.ENDC}").strip()
        
        scenarios = {
            "1": "accident",
            "2": "multiple",
            "3": "rush",
            "4": "major",
            "5": "night",
            "6": "transfer",
            "0": "quit"
        }
        
        if choice not in scenarios:
            print(f"{Colors.RED}Invalid choice. Please select 0-6{Colors.ENDC}")
            continue
        
        if choice == "0":
            print(f"\n{Colors.YELLOW}Shutting down system...{Colors.ENDC}")
            try:
                api_process.terminate()
                api_process.wait(timeout=5)
            except:
                api_process.kill()
            print(f"{Colors.GREEN}✅ System stopped{Colors.ENDC}")
            break
        
        scenario = scenarios[choice]
        print(f"\n{Colors.CYAN}Running scenario: {scenario}{Colors.ENDC}")
        launch_scenario(scenario)
        print_menu()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}System interrupted by user{Colors.ENDC}")
        sys.exit(0)
