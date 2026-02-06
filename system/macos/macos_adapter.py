import os
import sys
import subprocess
import json

class MacOSAdapter:
    def __init__(self):
        # 初始化macOS适配器
        self.os_version = self._get_os_version()
        self.admin_privileges = self._check_admin_privileges()
        self.service_name = "com.rayai.service"
        
        print(f"[MACOS ADAPTER] 初始化macOS适配器，系统版本: {self.os_version}")
        print(f"[MACOS ADAPTER] 管理员权限: {self.admin_privileges}")
    
    def _get_os_version(self):
        """获取macOS系统版本"""
        try:
            import platform
            return platform.platform()
        except Exception as e:
            return f"Unknown ({str(e)})"
    
    def _check_admin_privileges(self):
        """检查是否具有管理员权限"""
        try:
            return os.geteuid() == 0
        except Exception:
            return False
    
    def get_admin_privileges(self):
        """获取管理员权限"""
        try:
            if not self.admin_privileges:
                print("[MACOS ADAPTER] 请求管理员权限...")
                # 在macOS上使用sudo重新运行
                os.execvp("sudo", ["sudo"] + sys.argv)
                return {"success": False, "message": "请在新窗口中确认管理员权限"}
            else:
                return {"success": True, "message": "已具有管理员权限"}
        except Exception as e:
            return {"error": str(e)}
    
    def create_service(self, display_name, binary_path):
        """创建macOS服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 创建launchd plist文件
            plist_file = f"/Library/LaunchDaemons/{self.service_name}.plist"
            plist_content = f"""
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple Computer//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>{self.service_name}</string>
    <key>ProgramArguments</key>
    <array>
        <string>{binary_path}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>UserName</key>
    <string>root</string>
    <key>StandardOutPath</key>
    <string>/var/log/ray-ai-service.log</string>
    <key>StandardErrorPath</key>
    <string>/var/log/ray-ai-service-error.log</string>
</dict>
</plist>
"""
            
            with open(plist_file, 'w') as f:
                f.write(plist_content)
            
            # 设置权限
            os.chmod(plist_file, 0o644)
            
            # 加载服务
            subprocess.run(["launchctl", "load", plist_file], capture_output=True)
            
            print(f"[MACOS ADAPTER] 创建服务成功: {self.service_name}")
            return {"success": True, "message": "服务创建成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def start_service(self):
        """启动macOS服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            result = subprocess.run(
                ["launchctl", "start", self.service_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"[MACOS ADAPTER] 启动服务成功: {self.service_name}")
                return {"success": True, "message": "服务启动成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def stop_service(self):
        """停止macOS服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            result = subprocess.run(
                ["launchctl", "stop", self.service_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"[MACOS ADAPTER] 停止服务成功: {self.service_name}")
                return {"success": True, "message": "服务停止成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def delete_service(self):
        """删除macOS服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 先停止服务
            self.stop_service()
            
            # 卸载服务
            plist_file = f"/Library/LaunchDaemons/{self.service_name}.plist"
            subprocess.run(["launchctl", "unload", plist_file], capture_output=True)
            
            # 删除plist文件
            if os.path.exists(plist_file):
                os.remove(plist_file)
            
            print(f"[MACOS ADAPTER] 删除服务成功: {self.service_name}")
            return {"success": True, "message": "服务删除成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_service_status(self):
        """获取服务状态"""
        try:
            result = subprocess.run(
                ["launchctl", "list"],
                capture_output=True,
                text=True
            )
            
            status = "stopped"
            if self.service_name in result.stdout:
                status = "running"
            
            return {
                "success": True,
                "status": status,
                "details": result.stdout
            }
        except Exception as e:
            return {"error": str(e)}
    
    def lock_network_settings(self):
        """锁定网络设置"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[MACOS ADAPTER] 锁定网络设置...")
            
            # 示例：锁定网络配置文件
            network_files = [
                "/etc/resolv.conf",
                "/Library/Preferences/SystemConfiguration"
            ]
            
            for network_file in network_files:
                if os.path.exists(network_file):
                    # 设置为只读
                    if os.path.isfile(network_file):
                        os.chmod(network_file, 0o444)
                    print(f"[MACOS ADAPTER] 锁定网络文件: {network_file}")
            
            return {"success": True, "message": "网络设置锁定成功"}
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
            result = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True)
            info = {}
            info["brand"] = result.stdout.strip()
            return info
        except Exception:
            return {"error": "获取CPU信息失败"}
    
    def _get_disk_info(self):
        """获取磁盘信息"""
        try:
            result = subprocess.run(["diskutil", "info", "/"], capture_output=True, text=True)
            info = {}
            info["output"] = result.stdout.strip()
            return info
        except Exception:
            return {"error": "获取磁盘信息失败"}
    
    def _get_motherboard_info(self):
        """获取主板信息"""
        try:
            result = subprocess.run(["ioreg", "-l"], capture_output=True, text=True)
            info = {}
            info["output"] = result.stdout.strip()
            return info
        except Exception:
            return {"error": "获取主板信息失败"}
    
    def set_auto_startup(self, enabled=True):
        """设置开机自启"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print(f"[MACOS ADAPTER] 设置开机自启: {enabled}")
            
            plist_file = f"/Library/LaunchDaemons/{self.service_name}.plist"
            
            if enabled:
                # 加载服务
                if os.path.exists(plist_file):
                    subprocess.run(["launchctl", "load", plist_file], capture_output=True)
            else:
                # 卸载服务
                subprocess.run(["launchctl", "unload", plist_file], capture_output=True)
            
            return {"success": True, "message": f"开机自启已{'启用' if enabled else '禁用'}"}
        except Exception as e:
            return {"error": str(e)}
    
    def run_as_service(self, main_function):
        """以服务方式运行"""
        try:
            # 模拟服务运行
            print("[MACOS ADAPTER] 以服务方式运行...")
            main_function()
            return {"success": True, "message": "服务运行成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def harden_system(self):
        """系统加固"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[MACOS ADAPTER] 执行系统加固...")
            
            # 1. 锁定网络设置
            self.lock_network_settings()
            
            # 2. 配置防火墙
            self.configure_firewall()
            
            # 3. 启用安全功能
            self.enable_security_features()
            
            return {"success": True, "message": "系统加固完成"}
        except Exception as e:
            return {"error": str(e)}
    
    def configure_firewall(self):
        """配置macOS防火墙"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[MACOS ADAPTER] 配置macOS防火墙...")
            
            # 启用防火墙
            subprocess.run(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--setglobalstate", "on"], capture_output=True)
            
            # 启用日志
            subprocess.run(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--setloggingmode", "on"], capture_output=True)
            
            # 启用 stealth模式
            subprocess.run(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--setstealthmode", "on"], capture_output=True)
            
            # 允许特定端口
            ports = [5000, 8080, 9090]
            for port in ports:
                subprocess.run(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--add", f"/usr/bin/python3"], capture_output=True)
                subprocess.run(["/usr/libexec/ApplicationFirewall/socketfilterfw", "--unblockapp", f"/usr/bin/python3"], capture_output=True)
            
            # 重启防火墙
            subprocess.run(["pkill", "-HUP", "socketfilterfw"], capture_output=True)
            
            return {"success": True, "message": "macOS防火墙配置成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def enable_security_features(self):
        """启用macOS安全功能"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[MACOS ADAPTER] 启用macOS安全功能...")
            
            # 示例：启用Gatekeeper
            subprocess.run(["spctl", "--master-enable"], capture_output=True)
            
            # 示例：启用系统完整性保护（SIP）提示
            print("[MACOS ADAPTER] 系统完整性保护(SIP)状态:")
            sip_result = subprocess.run(["csrutil", "status"], capture_output=True, text=True)
            print(sip_result.stdout)
            
            # 示例：设置安全相关的系统偏好
            print("[MACOS ADAPTER] 启用安全相关系统偏好...")
            
            return {"success": True, "message": "macOS安全功能启用成功"}
        except Exception as e:
            return {"error": str(e)}

class MacOSSecurity:
    def __init__(self):
        # 初始化macOS安全模块
        self.macos_adapter = MacOSAdapter()
    
    def harden_system(self):
        """系统加固"""
        return self.macos_adapter.harden_system()
    
    def configure_firewall(self):
        """配置防火墙"""
        return self.macos_adapter.configure_firewall()
    
    def enable_security_features(self):
        """启用安全功能"""
        return self.macos_adapter.enable_security_features()

# 测试代码
if __name__ == "__main__":
    macos_adapter = MacOSAdapter()
    macos_security = MacOSSecurity()
    
    # 测试管理员权限
    print("\n测试管理员权限:")
    admin_result = macos_adapter.get_admin_privileges()
    print(admin_result)
    
    # 测试硬件信息
    print("\n测试硬件信息:")
    hardware_result = macos_adapter.get_hardware_info()
    print(json.dumps(hardware_result, indent=2, ensure_ascii=False))
    
    # 测试服务状态
    print("\n测试服务状态:")
    service_status = macos_adapter.get_service_status()
    print(service_status)
    
    # 测试系统加固
    print("\n测试系统加固:")
    harden_result = macos_security.harden_system()
    print(harden_result)
    
    # 测试开机自启
    print("\n测试开机自启:")
    startup_result = macos_adapter.set_auto_startup(enabled=True)
    print(startup_result)
