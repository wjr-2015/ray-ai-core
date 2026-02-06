import os
import sys
import subprocess
import json

class LinuxAdapter:
    def __init__(self):
        # 初始化Linux适配器
        self.os_version = self._get_os_version()
        self.admin_privileges = self._check_admin_privileges()
        self.service_name = "ray-ai-service"
        
        print(f"[LINUX ADAPTER] 初始化Linux适配器，系统版本: {self.os_version}")
        print(f"[LINUX ADAPTER] 管理员权限: {self.admin_privileges}")
    
    def _get_os_version(self):
        """获取Linux系统版本"""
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
                print("[LINUX ADAPTER] 请求管理员权限...")
                # 在Linux上使用sudo重新运行
                os.execvp("sudo", ["sudo"] + sys.argv)
                return {"success": False, "message": "请在新窗口中确认管理员权限"}
            else:
                return {"success": True, "message": "已具有管理员权限"}
        except Exception as e:
            return {"error": str(e)}
    
    def create_service(self, display_name, binary_path):
        """创建Linux服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 创建systemd服务文件
            service_file = f"/etc/systemd/system/{self.service_name}.service"
            service_content = f"""
[Unit]
Description={display_name}
After=network.target

[Service]
Type=simple
ExecStart={binary_path}
Restart=always
RestartSec=1
User=root

[Install]
WantedBy=multi-user.target
"""
            
            with open(service_file, 'w') as f:
                f.write(service_content)
            
            # 重新加载systemd配置
            subprocess.run(["systemctl", "daemon-reload"], capture_output=True)
            
            # 启用服务
            subprocess.run(["systemctl", "enable", self.service_name], capture_output=True)
            
            print(f"[LINUX ADAPTER] 创建服务成功: {self.service_name}")
            return {"success": True, "message": "服务创建成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def start_service(self):
        """启动Linux服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            result = subprocess.run(
                ["systemctl", "start", self.service_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"[LINUX ADAPTER] 启动服务成功: {self.service_name}")
                return {"success": True, "message": "服务启动成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def stop_service(self):
        """停止Linux服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            result = subprocess.run(
                ["systemctl", "stop", self.service_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"[LINUX ADAPTER] 停止服务成功: {self.service_name}")
                return {"success": True, "message": "服务停止成功"}
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    def delete_service(self):
        """删除Linux服务"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            # 先停止服务
            self.stop_service()
            
            # 禁用服务
            subprocess.run(["systemctl", "disable", self.service_name], capture_output=True)
            
            # 删除服务文件
            service_file = f"/etc/systemd/system/{self.service_name}.service"
            if os.path.exists(service_file):
                os.remove(service_file)
            
            # 重新加载systemd配置
            subprocess.run(["systemctl", "daemon-reload"], capture_output=True)
            
            print(f"[LINUX ADAPTER] 删除服务成功: {self.service_name}")
            return {"success": True, "message": "服务删除成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_service_status(self):
        """获取服务状态"""
        try:
            result = subprocess.run(
                ["systemctl", "status", self.service_name],
                capture_output=True,
                text=True
            )
            
            if "active (running)" in result.stdout:
                status = "running"
            elif "inactive (dead)" in result.stdout:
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
    
    def lock_network_settings(self):
        """锁定网络设置"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[LINUX ADAPTER] 锁定网络设置...")
            
            # 示例：锁定网络配置文件
            network_files = [
                "/etc/network/interfaces",
                "/etc/netplan",
                "/etc/sysconfig/network-scripts"
            ]
            
            for network_file in network_files:
                if os.path.exists(network_file):
                    # 设置为只读
                    os.chmod(network_file, 0o444)
                    print(f"[LINUX ADAPTER] 锁定网络文件: {network_file}")
            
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
            result = subprocess.run(["lscpu"], capture_output=True, text=True)
            info = {}
            for line in result.stdout.strip().split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    info[key.strip()] = value.strip()
            return info
        except Exception:
            return {"error": "获取CPU信息失败"}
    
    def _get_disk_info(self):
        """获取磁盘信息"""
        try:
            result = subprocess.run(["lsblk", "-o", "NAME,SERIAL,MODEL"], capture_output=True, text=True)
            info = {}
            info["output"] = result.stdout.strip()
            return info
        except Exception:
            return {"error": "获取磁盘信息失败"}
    
    def _get_motherboard_info(self):
        """获取主板信息"""
        try:
            result = subprocess.run(["dmidecode", "-t", "baseboard"], capture_output=True, text=True)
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
            
            print(f"[LINUX ADAPTER] 设置开机自启: {enabled}")
            
            if enabled:
                # 启用服务
                subprocess.run(["systemctl", "enable", self.service_name], capture_output=True)
            else:
                # 禁用服务
                subprocess.run(["systemctl", "disable", self.service_name], capture_output=True)
            
            return {"success": True, "message": f"开机自启已{'启用' if enabled else '禁用'}"}
        except Exception as e:
            return {"error": str(e)}
    
    def run_as_service(self, main_function):
        """以服务方式运行"""
        try:
            # 模拟服务运行
            print("[LINUX ADAPTER] 以服务方式运行...")
            main_function()
            return {"success": True, "message": "服务运行成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def harden_system(self):
        """系统加固"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[LINUX ADAPTER] 执行系统加固...")
            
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
        """配置Linux防火墙"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[LINUX ADAPTER] 配置Linux防火墙...")
            
            # 检查防火墙类型
            firewall_type = None
            if subprocess.run(["which", "ufw"], capture_output=True).returncode == 0:
                firewall_type = "ufw"
            elif subprocess.run(["which", "firewalld"], capture_output=True).returncode == 0:
                firewall_type = "firewalld"
            
            # 配置防火墙规则
            ports = [5000, 8080, 9090]
            
            if firewall_type == "ufw":
                # 启用ufw
                subprocess.run(["ufw", "enable"], capture_output=True)
                # 添加端口规则
                for port in ports:
                    subprocess.run(["ufw", "allow", str(port)], capture_output=True)
            elif firewall_type == "firewalld":
                # 启用firewalld
                subprocess.run(["systemctl", "start", "firewalld"], capture_output=True)
                subprocess.run(["systemctl", "enable", "firewalld"], capture_output=True)
                # 添加端口规则
                for port in ports:
                    subprocess.run(["firewall-cmd", "--permanent", "--add-port", f"{port}/tcp"], capture_output=True)
                # 重新加载规则
                subprocess.run(["firewall-cmd", "--reload"], capture_output=True)
            else:
                print("[LINUX ADAPTER] 未检测到支持的防火墙，跳过配置")
            
            return {"success": True, "message": "Linux防火墙配置成功"}
        except Exception as e:
            return {"error": str(e)}
    
    def enable_security_features(self):
        """启用Linux安全功能"""
        try:
            if not self.admin_privileges:
                return {"error": "需要管理员权限"}
            
            print("[LINUX ADAPTER] 启用Linux安全功能...")
            
            # 示例：启用安全相关服务
            security_services = [
                "fail2ban",
                "auditd"
            ]
            
            for service in security_services:
                try:
                    # 检查服务是否存在
                    if subprocess.run(["which", service], capture_output=True).returncode == 0:
                        # 启动并启用服务
                        subprocess.run(["systemctl", "start", service], capture_output=True)
                        subprocess.run(["systemctl", "enable", service], capture_output=True)
                        print(f"[LINUX ADAPTER] 启用安全服务: {service}")
                except Exception:
                    pass
            
            # 示例：设置安全相关内核参数
            try:
                with open("/etc/sysctl.conf", "a") as f:
                    f.write("\n# Ray AI Security Settings\n")
                    f.write("net.ipv4.tcp_syncookies = 1\n")
                    f.write("net.ipv4.conf.all.rp_filter = 1\n")
                    f.write("net.ipv4.conf.default.rp_filter = 1\n")
                # 应用内核参数
                subprocess.run(["sysctl", "-p"], capture_output=True)
            except Exception:
                pass
            
            return {"success": True, "message": "Linux安全功能启用成功"}
        except Exception as e:
            return {"error": str(e)}

class LinuxSecurity:
    def __init__(self):
        # 初始化Linux安全模块
        self.linux_adapter = LinuxAdapter()
    
    def harden_system(self):
        """系统加固"""
        return self.linux_adapter.harden_system()
    
    def configure_firewall(self):
        """配置防火墙"""
        return self.linux_adapter.configure_firewall()
    
    def enable_security_features(self):
        """启用安全功能"""
        return self.linux_adapter.enable_security_features()

# 测试代码
if __name__ == "__main__":
    linux_adapter = LinuxAdapter()
    linux_security = LinuxSecurity()
    
    # 测试管理员权限
    print("\n测试管理员权限:")
    admin_result = linux_adapter.get_admin_privileges()
    print(admin_result)
    
    # 测试硬件信息
    print("\n测试硬件信息:")
    hardware_result = linux_adapter.get_hardware_info()
    print(json.dumps(hardware_result, indent=2, ensure_ascii=False))
    
    # 测试服务状态
    print("\n测试服务状态:")
    service_status = linux_adapter.get_service_status()
    print(service_status)
    
    # 测试系统加固
    print("\n测试系统加固:")
    harden_result = linux_security.harden_system()
    print(harden_result)
    
    # 测试开机自启
    print("\n测试开机自启:")
    startup_result = linux_adapter.set_auto_startup(enabled=True)
    print(startup_result)
