import os
import sys
import platform
import json

class CrossPlatformAdapter:
    def __init__(self):
        # 初始化跨平台适配器
        self.platform = self._get_platform()
        self.os_version = self._get_os_version()
        self.admin_privileges = self._check_admin_privileges()
        
        print(f"[CROSS PLATFORM] 初始化跨平台适配器，平台: {self.platform}")
        print(f"[CROSS PLATFORM] 系统版本: {self.os_version}")
        print(f"[CROSS PLATFORM] 管理员权限: {self.admin_privileges}")
    
    def _get_platform(self):
        """获取当前平台"""
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        elif system == "linux":
            return "linux"
        elif system == "darwin":
            return "macos"
        else:
            return "unknown"
    
    def _get_os_version(self):
        """获取系统版本"""
        try:
            return platform.platform()
        except Exception as e:
            return f"Unknown ({str(e)})"
    
    def _check_admin_privileges(self):
        """检查是否具有管理员权限"""
        try:
            if self.platform == "windows":
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            elif self.platform in ["linux", "macos"]:
                return os.geteuid() == 0
            else:
                return False
        except Exception:
            return False
    
    def get_admin_privileges(self):
        """获取管理员权限"""
        try:
            if not self.admin_privileges:
                print("[CROSS PLATFORM] 请求管理员权限...")
                if self.platform == "windows":
                    import ctypes
                    ctypes.windll.shell32.ShellExecuteW(
                        None, "runas", sys.executable, " ".join(sys.argv), None, 1
                    )
                elif self.platform == "linux":
                    # 在Linux上使用sudo重新运行
                    os.execvp("sudo", ["sudo"] + sys.argv)
                elif self.platform == "macos":
                    # 在macOS上使用sudo重新运行
                    os.execvp("sudo", ["sudo"] + sys.argv)
                return {"success": False, "message": "请在新窗口中确认管理员权限"}
            else:
                return {"success": True, "message": "已具有管理员权限"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_hardware_info(self):
        """获取硬件信息"""
        try:
            if self.platform == "windows":
                return self._get_windows_hardware_info()
            elif self.platform == "linux":
                return self._get_linux_hardware_info()
            elif self.platform == "macos":
                return self._get_macos_hardware_info()
            else:
                return {"error": "Unsupported platform"}
        except Exception as e:
            return {"error": str(e)}
    
    def _get_windows_hardware_info(self):
        """获取Windows硬件信息"""
        try:
            import subprocess
            hardware_info = {}
            
            # 获取CPU信息
            cpu_cmd = "wmic cpu get name,processorid /format:list"
            cpu_result = subprocess.run(cpu_cmd, shell=True, capture_output=True, text=True)
            cpu_info = {}
            for line in cpu_result.stdout.strip().split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    cpu_info[key.strip()] = value.strip()
            hardware_info["cpu"] = cpu_info
            
            # 获取磁盘信息
            disk_cmd = "wmic diskdrive get serialnumber,model /format:list"
            disk_result = subprocess.run(disk_cmd, shell=True, capture_output=True, text=True)
            disk_info = {}
            for line in disk_result.stdout.strip().split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    disk_info[key.strip()] = value.strip()
            hardware_info["disk"] = disk_info
            
            # 获取主板信息
            motherboard_cmd = "wmic baseboard get product,serialnumber /format:list"
            motherboard_result = subprocess.run(motherboard_cmd, shell=True, capture_output=True, text=True)
            motherboard_info = {}
            for line in motherboard_result.stdout.strip().split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    motherboard_info[key.strip()] = value.strip()
            hardware_info["motherboard"] = motherboard_info
            
            return {"success": True, "hardware_info": hardware_info}
        except Exception:
            return {"error": "获取Windows硬件信息失败"}
    
    def _get_linux_hardware_info(self):
        """获取Linux硬件信息"""
        try:
            import subprocess
            hardware_info = {}
            
            # 获取CPU信息
            cpu_info = {}
            try:
                cpu_result = subprocess.run(["lscpu"], capture_output=True, text=True)
                for line in cpu_result.stdout.strip().split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        cpu_info[key.strip()] = value.strip()
            except Exception:
                pass
            hardware_info["cpu"] = cpu_info
            
            # 获取磁盘信息
            disk_info = {}
            try:
                disk_result = subprocess.run(["lsblk", "-o", "NAME,SERIAL,MODEL"], capture_output=True, text=True)
                disk_info["output"] = disk_result.stdout.strip()
            except Exception:
                pass
            hardware_info["disk"] = disk_info
            
            # 获取主板信息
            motherboard_info = {}
            try:
                motherboard_result = subprocess.run(["dmidecode", "-t", "baseboard"], capture_output=True, text=True)
                motherboard_info["output"] = motherboard_result.stdout.strip()
            except Exception:
                pass
            hardware_info["motherboard"] = motherboard_info
            
            return {"success": True, "hardware_info": hardware_info}
        except Exception:
            return {"error": "获取Linux硬件信息失败"}
    
    def _get_macos_hardware_info(self):
        """获取macOS硬件信息"""
        try:
            import subprocess
            hardware_info = {}
            
            # 获取CPU信息
            cpu_info = {}
            try:
                cpu_result = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True)
                cpu_info["brand"] = cpu_result.stdout.strip()
            except Exception:
                pass
            hardware_info["cpu"] = cpu_info
            
            # 获取磁盘信息
            disk_info = {}
            try:
                disk_result = subprocess.run(["diskutil", "info", "/"], capture_output=True, text=True)
                disk_info["output"] = disk_result.stdout.strip()
            except Exception:
                pass
            hardware_info["disk"] = disk_info
            
            # 获取主板信息
            motherboard_info = {}
            try:
                motherboard_result = subprocess.run(["ioreg", "-l"], capture_output=True, text=True)
                motherboard_info["output"] = motherboard_result.stdout.strip()
            except Exception:
                pass
            hardware_info["motherboard"] = motherboard_info
            
            return {"success": True, "hardware_info": hardware_info}
        except Exception:
            return {"error": "获取macOS硬件信息失败"}
    
    def get_platform_specific_adapter(self):
        """获取平台特定的适配器"""
        try:
            # 添加项目根目录到Python路径
            import sys
            import os
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            if project_root not in sys.path:
                sys.path.append(project_root)
            
            if self.platform == "windows":
                from system.windows.windows_adapter import WindowsAdapter
                return WindowsAdapter()
            elif self.platform == "linux":
                from system.linux.linux_adapter import LinuxAdapter
                return LinuxAdapter()
            elif self.platform == "macos":
                from system.macos.macos_adapter import MacOSAdapter
                return MacOSAdapter()
            else:
                return None
        except ImportError as e:
            print(f"[CROSS PLATFORM] 导入平台适配器失败: {e}")
            return None
    
    def platform_specific_operation(self, operation, **kwargs):
        """执行平台特定操作"""
        adapter = self.get_platform_specific_adapter()
        if adapter and hasattr(adapter, operation):
            return getattr(adapter, operation)(**kwargs)
        else:
            return {"error": f"Operation {operation} not supported on {self.platform}"}

class CrossPlatformSecurity:
    def __init__(self):
        # 初始化跨平台安全模块
        self.cross_platform_adapter = CrossPlatformAdapter()
        self.platform = self.cross_platform_adapter.platform
    
    def harden_system(self):
        """系统加固"""
        try:
            print(f"[CROSS PLATFORM SECURITY] 在{self.platform}上执行系统加固...")
            
            # 调用平台特定的系统加固方法
            result = self.cross_platform_adapter.platform_specific_operation("harden_system")
            
            if "error" not in result:
                print(f"[CROSS PLATFORM SECURITY] {self.platform}系统加固完成")
            
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def configure_firewall(self):
        """配置防火墙"""
        try:
            print(f"[CROSS PLATFORM SECURITY] 在{self.platform}上配置防火墙...")
            
            # 调用平台特定的防火墙配置方法
            result = self.cross_platform_adapter.platform_specific_operation("configure_firewall")
            
            if "error" not in result:
                print(f"[CROSS PLATFORM SECURITY] {self.platform}防火墙配置完成")
            
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def enable_security_features(self):
        """启用安全功能"""
        try:
            print(f"[CROSS PLATFORM SECURITY] 在{self.platform}上启用安全功能...")
            
            # 调用平台特定的安全功能启用方法
            result = self.cross_platform_adapter.platform_specific_operation("enable_security_features")
            
            if "error" not in result:
                print(f"[CROSS PLATFORM SECURITY] {self.platform}安全功能启用完成")
            
            return result
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    cross_platform = CrossPlatformAdapter()
    cross_platform_security = CrossPlatformSecurity()
    
    # 测试管理员权限
    print("\n测试管理员权限:")
    admin_result = cross_platform.get_admin_privileges()
    print(admin_result)
    
    # 测试硬件信息
    print("\n测试硬件信息:")
    hardware_result = cross_platform.get_hardware_info()
    print(json.dumps(hardware_result, indent=2, ensure_ascii=False))
    
    # 测试系统加固
    print("\n测试系统加固:")
    harden_result = cross_platform_security.harden_system()
    print(harden_result)
    
    # 测试防火墙配置
    print("\n测试防火墙配置:")
    firewall_result = cross_platform_security.configure_firewall()
    print(firewall_result)
