import time
import requests
from typing import Optional, Dict, Any

class TimeSyncChecker:
    """Check and report time synchronization issues"""
    
    NTP_SERVERS = [
        'time.google.com',
        'time.windows.com', 
        'pool.ntp.org',
        'time.apple.com'
    ]
    
    @staticmethod
    def get_network_time(server: str = 'time.google.com', timeout: int = 5) -> Optional[float]:
        """Get current time from NTP server"""
        try:
            import socket
            import struct
            
            # NTP protocol implementation
            client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            client.settimeout(timeout)
            
            # NTP protocol data
            data = b'\x1b' + 47 * b'\0'
            client.sendto(data, (server, 123))
            data, address = client.recvfrom(1024)
            
            if data:
                ntp_time = struct.unpack('!12I', data)[10]
                ntp_time -= 2208988800  # Convert NTP time to Unix timestamp
                return ntp_time
                
        except Exception:
            pass
        
        return None
    
    @staticmethod
    def check_time_sync() -> Dict[str, Any]:
        """Check if system time is synchronized with network time"""
        local_time = time.time()
        network_time = None
        used_server = None
        
        # Try multiple NTP servers
        for server in TimeSyncChecker.NTP_SERVERS:
            network_time = TimeSyncChecker.get_network_time(server)
            if network_time:
                used_server = server
                break
        
        if not network_time:
            return {
                "status": "error",
                "message": "Could not reach any NTP servers",
                "local_time": local_time,
                "network_time": None,
                "difference": None
            }
        
        time_diff = local_time - network_time
        abs_diff = abs(time_diff)
        
        if abs_diff < 1:
            status = "perfect"
            message = "Time is perfectly synchronized"
        elif abs_diff < 5:
            status = "good" 
            message = "Time synchronization is good"
        elif abs_diff < 30:
            status = "warning"
            message = "Time is slightly out of sync (TOTP may not work)"
        else:
            status = "error"
            message = "Time is significantly out of sync (TOTP will not work)"
        
        return {
            "status": status,
            "message": message,
            "local_time": local_time,
            "network_time": network_time,
            "difference": time_diff,
            "absolute_difference": abs_diff,
            "server": used_server
        }
    
    @staticmethod
    def print_time_sync_report():
        """Print a detailed time synchronization report"""
        print("🕒 Time Synchronization Check")
        print("=" * 50)
        
        result = TimeSyncChecker.check_time_sync()
        
        if result["status"] == "error" and result["network_time"] is None:
            print("❌ Could not check time synchronization")
            print("   Make sure you're connected to the internet")
            return False
        
        print(f"Local time:    {time.ctime(result['local_time'])}")
        print(f"Network time:  {time.ctime(result['network_time'])}")
        print(f"Difference:    {result['difference']:+.2f} seconds")
        print(f"Status:        {result['message']}")
        print(f"NTP Server:    {result['server']}")
        
        if result["status"] in ["warning", "error"]:
            print()
            print("⚠️  Time sync issues can cause TOTP codes to fail!")
            print("   Please synchronize your system clock.")
        
        return result["status"] not in ["warning", "error"]