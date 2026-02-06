import os
import sys
import ctypes
import winreg
import subprocess
import json

class WindowsAdapter:
    def __init__(self):
        # 初始化Windows适配器
        self.os_version = self._get_os_version()
        self.admin_privileges = self._check_admin_privileges()
        self.service_name = "RayAIService"
        
        print(f"[WINDOWS ADAPTER] 初始化Windows适配器，系统版本: {self.os_version}")
        print(f"[WINDOWS ADAPTER] 管理员权限: {self.admin_privileges}")
    
    def _get_os_version(self):
        """获取Windows系统版本"""
        try:
            import platform
            return platform.platform()
        except Exception as e:
            return f"Unknown ({str(e)})"
    
    def _check_admin_privileges(self):
        """检查是否具有管理员权限"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False
    
    def get_admin_privileges(self):
        """获取管理员权限"""
        try:
            if not self.admin_privileges:
                print("[WINDOWS ADAPTER] 请求管理员权限...")
                # 重新启动程序获取管理员权限
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
                return {"success": False, "message": "请在新窗口中确认管理员权限"}
            else:
                return {"success": True, "message": "已具有管理员权限"}
        except Exception as e:
            return {"error": str(e)}
    
    def modify_registry(self, key_path, value_name, value_data, value_type=winreg.REG_SZ):
        """修改注册表"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 打开注册表项
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                key_path,
                0,
                winreg.KEY_SET_VALUE
            )
            
            # 设置值
            winreg.SetValueEx(key, value_name, 0, value_type, value_data)
            winreg.CloseKey(key)
            
            print(f"[WINDOWS ADAPTER] 修改注册表: {key_path}\\{value_name} = {value_data}")
            return {"success": True, "message": "注册表修改成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def create_service(self, display_name, binary_path):
        """创建Windows服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 使用sc命令创建服务
            cmd = f'sc create "{self.service_name}" binPath= "{binary_path}" DisplayName= "{display_name}" start= auto'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"[WINDOWS ADAPTER] 创建服务成功: {self.service_name}")
                return {"success": True, "message": "服务创建成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def start_service(self):
        """启动Windows服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            cmd = f'sc start "{self.service_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"[WINDOWS ADAPTER] 启动服务成功: {self.service_name}")
                return {"success": True, "message": "服务启动成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def stop_service(self):
        """停止Windows服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            cmd = f'sc stop "{self.service_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"[WINDOWS ADAPTER] 停止服务成功: {self.service_name}")
                return {"success": True, "message": "服务停止成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def delete_service(self):
        """删除Windows服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 先停止服务
            self.stop_service()
            
            # 删除服务
            cmd = f'sc delete "{self.service_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"[WINDOWS ADAPTER] 删除服务成功: {self.service_name}")
                return {"success": True, "message": "服务删除成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def get_service_status(self):
        """获取服务状态"""
        try:
            cmd = f'sc query "{self.service_name}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if "RUNNING" in result.stdout:
                status = "running"
            elif "STOPPED" in result.stdout:
                status = "stopped"
            else:
                status = "unknown"
            
            return {
                "success": True,
                "status": status,
                "details": result.stdout
            }
        except Exception as e:
            return {"error": str(e)}
    
    def lock_tcpip_settings(self):
        """锁定TCP/IP设置"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 模拟锁定TCP/IP设置
            # 实际项目中会：
            # 1. 修改注册表中的TCP/IP相关项
            # 2. 设置为只读或监控修改
            
            print("[WINDOWS ADAPTER] 锁定TCP/IP设置...")
            
            # 示例：修改TCP/IP注册表项
            tcpip_path = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters"
            result = self.modify_registry(
                tcpip_path,
                "EnableSecurityFilters",
                1,
                winreg.REG_DWORD
            )
            
            if "success" in result:
                print("[WINDOWS ADAPTER] TCP/IP设置锁定成功")
                return {"success": True, "message": "TCP/IP设置锁定成功"}
            else:
                return result
        except Exception as e:
            return {"error": str(e)}
    
    def get_hardware_info(self):
        """获取硬件信息"""
        try:
            hardware_info = {
                "cpu": self._get_cpu_info(),
                "disk": self._get_disk_info(),
                "motherboard": self._get_motherboard_info()
            }
            
            return {"success": True, "hardware_info": hardware_info}
        except Exception as e:
            return {"error": str(e)}
    
    def _get_cpu_info(self):
        """获取CPU信息"""
        try:
            cmd = "wmic cpu get name,processorid /format:list"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            info = {}
            for line in result.stdout.strip().split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    info[key.strip()] = value.strip()
            return info
        except Exception:
            return {"error": "获取CPU信息失败"}
    
    def _get_disk_info(self):
        """获取磁盘信息"""
        try:
            cmd = "wmic diskdrive get serialnumber,model /format:list"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            info = {}
            for line in result.stdout.strip().split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    info[key.strip()] = value.strip()
            return info
        except Exception:
            return {"error": "获取磁盘信息失败"}
    
    def _get_motherboard_info(self):
        """获取主板信息"""
        try:
            cmd = "wmic baseboard get product,serialnumber /format:list"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            info = {}
            for line in result.stdout.strip().split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    info[key.strip()] = value.strip()
            return info
        except Exception:
            return {"error": "获取主板信息失败"}
    
    def set_auto_startup(self, enabled=True):
        """设置开机自启"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 模拟设置开机自启
            # 实际项目中会：
            # 1. 创建注册表自启项
            # 2. 或设置服务为自动启动
            
            print(f"[WINDOWS ADAPTER] 设置开机自启: {enabled}")
            
            # 示例：创建注册表自启项
            startup_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
            if enabled:
                # 添加自启项
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    startup_path,
                    0,
                    winreg.KEY_SET_VALUE
                )
                winreg.SetValueEx(
                    key,
                    "RayAI",
                    0,
                    winreg.REG_SZ,
                    sys.executable
                )
                winreg.CloseKey(key)
            else:
                # 删除自启项
                try:
                    key = winreg.OpenKey(
                        winreg.HKEY_CURRENT_USER,
                        startup_path,
                        0,
                        winreg.KEY_SET_VALUE
                    )
                    winreg.DeleteValue(key, "RayAI")
                    winreg.CloseKey(key)
                except FileNotFoundError:
                    pass
            
            return {"success": True, "message": f"开机自启已{'启用' if enabled else '禁用'}"}
        except Exception as e:
            return {"error": str(e)}
    
    def run_as_service(self, main_function):
        """以服务方式运行"""
        try:
            # 模拟服务运行
            # 实际项目中会使用Windows服务框架
            print("[WINDOWS ADAPTER] 以服务方式运行...")
            main_function()
            return {"success": True, "message": "服务运行成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def harden_system(self):
        """系统加固"""
        try:
            from system.windows.windows_adapter import WindowsSecurity
            windows_security = WindowsSecurity()
            return windows_security.harden_system()
        except Exception as e:
            return {"error": str(e)}
    
    def configure_firewall(self):
        """配置防火墙"""
        try:
            from system.windows.windows_adapter import WindowsSecurity
            windows_security = WindowsSecurity()
            return windows_security.configure_firewall()
        except Exception as e:
            return {"error": str(e)}
    
    def enable_security_features(self):
        """启用安全功能"""
        try:
            from system.windows.windows_adapter import WindowsSecurity
            windows_security = WindowsSecurity()
            return windows_security.enable_windows_defender()
        except Exception as e:
            return {"error": str(e)}

class WindowsSecurity:
    def __init__(self):
        # 初始化Windows安全模块
        self.windows_adapter = WindowsAdapter()
    
    def enable_windows_defender(self):
        """启用Windows Defender"""
        try:
            if not self.windows_adapter.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 模拟启用Windows Defender
            print("[WINDOWS SECURITY] 启用Windows Defender...")
            return {"success": True, "message": "Windows Defender已启用"}
        except Exception as e:
            return {"error": str(e)}
    
    def configure_firewall(self):
        """配置Windows防火墙"""
        try:
            if not self.windows_adapter.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 模拟配置防火墙
            print("[WINDOWS SECURITY] 配置Windows防火墙...")
            
            # 示例：添加防火墙规则
            ports = [5000, 8080, 9090]
            for port in ports:
                cmd = f'netsh advfirewall firewall add rule name="Ray AI Port {port}" dir=in action=allow protocol=TCP localport={port}'
                subprocess.run(cmd, shell=True, capture_output=True)
            
            return {"success": True, "message": "Windows防火墙配置成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def harden_system(self):
        """系统加固"""
        try:
            if not self.windows_adapter.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[WINDOWS SECURITY] 执行系统加固...")
            
            # 1. 锁定TCP/IP设置
            self.windows_adapter.lock_tcpip_settings()
            
            # 2. 配置防火墙
            self.configure_firewall()
            
            # 3. 启用Windows Defender
            self.enable_windows_defender()
            
            return {"success": True, "message": "系统加固完成"}
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    windows_adapter = WindowsAdapter()
    windows_security = WindowsSecurity()
    
    # 测试管理员权限
    print("\n测试管理员权限:")
    admin_result = windows_adapter.get_admin_privileges()
    print(admin_result)
    
    # 测试硬件信息
    print("\n测试硬件信息:")
    hardware_result = windows_adapter.get_hardware_info()
    print(json.dumps(hardware_result, indent=2, ensure_ascii=False))
    
    # 测试服务状态
    print("\n测试服务状态:")
    service_status = windows_adapter.get_service_status()
    print(service_status)
    
    # 测试系统加固
    print("\n测试系统加固:")
    harden_result = windows_security.harden_system()
    print(harden_result)
    
    # 测试开机自启
    print("\n测试开机自启:")
    startup_result = windows_adapter.set_auto_startup(enabled=True)
    print(startup_result)
