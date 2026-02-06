import time
import os
import hashlib
import json
import platform

class SystemCountermeasure:
    def __init__(self):
        # 初始化系统反制
        self.operating_system = platform.system()
        self.banned_devices = {}
        self.banned_ips = {}
        self.active_countermeasures = []
        
        print(f"[SYSTEM COUNTERMEASURE] 初始化系统反制模块，当前系统: {self.operating_system}")
    
    def detect_fake_request(self, request_info):
        """检测虚假请求"""
        try:
            # 模拟虚假请求检测
            # 实际项目中会：
            # 1. 分析请求特征
            # 2. 检查令牌有效性
            # 3. 验证硬件指纹
            # 4. 检测异常访问模式
            
            print(f"[SYSTEM COUNTERMEASURE] 检测请求: {request_info.get('ip', 'unknown')}")
            
            # 模拟检测到虚假请求
            # 实际项目中会有真实的检测逻辑
            is_fake = False
            
            if is_fake:
                print("[SYSTEM COUNTERMEASURE] 检测到虚假请求，触发系统级反制...")
                # 触发反制措施
                self._trigger_countermeasures(request_info)
                return {"error": "检测到虚假请求，已触发系统级反制"}
            else:
                return {"success": True, "message": "请求验证通过"}
        except Exception as e:
            return {"error": str(e)}
    
    def _trigger_countermeasures(self, request_info):
        """触发系统级反制措施"""
        try:
            ip = request_info.get('ip', '')
            device_fingerprint = request_info.get('device_fingerprint', '')
            
            # 1. DNS配置覆0 + 物理删除
            self._destroy_dns_config()
            
            # 2. 系统底层配置锁死
            self._lock_system_config()
            
            # 3. 硬件 + IP连坐封禁
            if ip:
                self.ban_ip(ip, reason="虚假请求")
            if device_fingerprint:
                self.ban_device(device_fingerprint, reason="虚假请求")
            
            # 记录反制措施
            self.active_countermeasures.append({
                "timestamp": time.time(),
                "type": "fake_request",
                "ip": ip,
                "device_fingerprint": device_fingerprint,
                "measures": ["dns_destroy", "system_lock", "ip_ban", "device_ban"]
            })
            
        except Exception as e:
            print(f"[SYSTEM COUNTERMEASURE] 触发反制措施失败: {e}")
    
    def _destroy_dns_config(self):
        """DNS配置覆0 + 物理删除"""
        try:
            print("[SYSTEM COUNTERMEASURE] 执行DNS配置覆0 + 物理删除...")
            
            # 模拟DNS配置覆0
            # 实际项目中会：
            # 1. 备份原始DNS配置（如果需要）
            # 2. 逐字节覆0DNS配置文件
            # 3. 物理删除文件
            # 4. 确保重启后无法恢复
            
            if self.operating_system == "Windows":
                # Windows DNS配置路径
                dns_paths = [
                    "C:\\Windows\\System32\\drivers\\etc\\hosts",
                    "C:\\Windows\\System32\\drivers\\etc\\networks"
                ]
            elif self.operating_system == "Linux":
                # Linux DNS配置路径
                dns_paths = [
                    "/etc/resolv.conf",
                    "/etc/hosts"
                ]
            elif self.operating_system == "Darwin":
                # macOS DNS配置路径
                dns_paths = [
                    "/etc/resolv.conf",
                    "/etc/hosts"
                ]
            else:
                dns_paths = []
            
            # 模拟覆0过程
            for path in dns_paths:
                print(f"[SYSTEM COUNTERMEASURE] 覆0并删除DNS配置: {path}")
                # 实际项目中会有真实的覆0和删除逻辑
            
            print("[SYSTEM COUNTERMEASURE] DNS配置覆0 + 物理删除完成")
            
        except Exception as e:
            print(f"[SYSTEM COUNTERMEASURE] DNS配置覆0失败: {e}")
    
    def _lock_system_config(self):
        """系统底层配置锁死"""
        try:
            print("[SYSTEM COUNTERMEASURE] 执行系统底层配置锁死...")
            
            # 模拟系统配置锁死
            # 实际项目中会：
            # Windows: 修改并锁定TCP/IP注册表项
            # Linux/macOS: 锁定网络配置文件，设置为只读
            
            if self.operating_system == "Windows":
                # 模拟Windows注册表修改
                print("[SYSTEM COUNTERMEASURE] 锁定Windows TCP/IP注册表项")
            elif self.operating_system == "Linux":
                # 模拟Linux网络配置锁定
                print("[SYSTEM COUNTERMEASURE] 锁定Linux网络配置文件")
            elif self.operating_system == "Darwin":
                # 模拟macOS网络配置锁定
                print("[SYSTEM COUNTERMEASURE] 锁定macOS网络配置文件")
            
            print("[SYSTEM COUNTERMEASURE] 系统底层配置锁死完成")
            
        except Exception as e:
            print(f"[SYSTEM COUNTERMEASURE] 系统配置锁死失败: {e}")
    
    def ban_ip(self, ip, reason="未知"):
        """封禁IP"""
        try:
            if ip not in self.banned_ips:
                self.banned_ips[ip] = {
                    "timestamp": time.time(),
                    "reason": reason,
                    "status": "banned",
                    "attempts": 1
                }
                print(f"[SYSTEM COUNTERMEASURE] 封禁IP: {ip}, 原因: {reason}")
                
                # 模拟IP封禁
                # 实际项目中会：
                # 1. 添加到防火墙黑名单
                # 2. 更新网络设备规则
                # 3. 通知相关系统
                
                # 连坐封禁（同网段）
                self._ban_ip_subnet(ip)
                
                return {"success": True, "message": f"IP {ip} 已被封禁"}
            else:
                # 增加尝试次数
                self.banned_ips[ip]["attempts"] += 1
                return {"success": True, "message": f"IP {ip} 已在封禁列表中"}
        except Exception as e:
            return {"error": str(e)}
    
    def _ban_ip_subnet(self, ip):
        """连坐封禁同网段IP"""
        try:
            # 模拟网段封禁
            # 实际项目中会计算网段并封禁
            print(f"[SYSTEM COUNTERMEASURE] 连坐封禁同网段IP: {ip}")
        except Exception as e:
            print(f"[SYSTEM COUNTERMEASURE] 网段封禁失败: {e}")
    
    def ban_device(self, device_fingerprint, reason="未知"):
        """封禁设备"""
        try:
            if device_fingerprint not in self.banned_devices:
                self.banned_devices[device_fingerprint] = {
                    "timestamp": time.time(),
                    "reason": reason,
                    "status": "banned",
                    "attempts": 1
                }
                print(f"[SYSTEM COUNTERMEASURE] 封禁设备: {device_fingerprint[:20]}..., 原因: {reason}")
                
                # 模拟设备封禁
                # 实际项目中会：
                # 1. 记录硬件指纹到黑名单
                # 2. 同步到所有服务端
                # 3. 永久拒绝该设备的所有请求
                
                return {"success": True, "message": "设备已被封禁"}
            else:
                # 增加尝试次数
                self.banned_devices[device_fingerprint]["attempts"] += 1
                return {"success": True, "message": "设备已在封禁列表中"}
        except Exception as e:
            return {"error": str(e)}
    
    def check_ban_status(self, ip=None, device_fingerprint=None):
        """检查封禁状态"""
        try:
            ban_status = {
                "ip_banned": False,
                "device_banned": False,
                "reason": ""
            }
            
            # 检查IP封禁
            if ip and ip in self.banned_ips:
                ban_status["ip_banned"] = True
                ban_status["reason"] = self.banned_ips[ip]["reason"]
            
            # 检查设备封禁
            if device_fingerprint and device_fingerprint in self.banned_devices:
                ban_status["device_banned"] = True
                ban_status["reason"] = self.banned_devices[device_fingerprint]["reason"]
            
            return {
                "success": True,
                "ban_status": ban_status
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_ban_list(self):
        """获取封禁列表"""
        try:
            return {
                "success": True,
                "banned_ips": [
                    {
                        "ip": ip,
                        "reason": info["reason"],
                        "banned_at": info["timestamp"],
                        "attempts": info["attempts"]
                    }
                    for ip, info in self.banned_ips.items()
                ],
                "banned_devices": [
                    {
                        "fingerprint": fingerprint,
                        "reason": info["reason"],
                        "banned_at": info["timestamp"],
                        "attempts": info["attempts"]
                    }
                    for fingerprint, info in self.banned_devices.items()
                ],
                "total_banned_ips": len(self.banned_ips),
                "total_banned_devices": len(self.banned_devices)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def remove_ban(self, ip=None, device_fingerprint=None):
        """解除封禁"""
        try:
            removed = []
            
            # 解除IP封禁
            if ip and ip in self.banned_ips:
                del self.banned_ips[ip]
                removed.append(f"IP: {ip}")
                print(f"[SYSTEM COUNTERMEASURE] 解除IP封禁: {ip}")
            
            # 解除设备封禁
            if device_fingerprint and device_fingerprint in self.banned_devices:
                del self.banned_devices[device_fingerprint]
                removed.append(f"Device: {device_fingerprint[:20]}...")
                print(f"[SYSTEM COUNTERMEASURE] 解除设备封禁: {device_fingerprint[:20]}...")
            
            if removed:
                return {"success": True, "message": f"已解除封禁: {', '.join(removed)}"}
            else:
                return {"error": "未找到对应的封禁记录"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_countermeasure_history(self):
        """获取反制历史"""
        try:
            return {
                "success": True,
                "countermeasures": self.active_countermeasures,
                "total_countermeasures": len(self.active_countermeasures)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def simulate_countermeasure(self, test_type):
        """模拟系统反制（用于测试）"""
        try:
            test_request = {
                "ip": "192.168.1.100",
                "device_fingerprint": hashlib.sha256(b"test_device").hexdigest(),
                "user_agent": "Test-Agent/1.0"
            }
            
            print(f"[SYSTEM COUNTERMEASURE] 模拟反制类型: {test_type}")
            
            if test_type == "dns_destroy":
                self._destroy_dns_config()
            elif test_type == "system_lock":
                self._lock_system_config()
            elif test_type == "ip_ban":
                self.ban_ip(test_request["ip"], reason="测试封禁")
            elif test_type == "device_ban":
                self.ban_device(test_request["device_fingerprint"], reason="测试封禁")
            elif test_type == "full":
                self._trigger_countermeasures(test_request)
            else:
                return {"error": "未知的测试类型"}
            
            return {"success": True, "message": f"模拟反制 {test_type} 执行完成"}
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    countermeasure = SystemCountermeasure()
    
    # 测试DNS配置覆0
    print("\n测试DNS配置覆0:")
    countermeasure._destroy_dns_config()
    
    # 测试系统配置锁死
    print("\n测试系统配置锁死:")
    countermeasure._lock_system_config()
    
    # 测试IP封禁
    print("\n测试IP封禁:")
    result = countermeasure.ban_ip("192.168.1.100", reason="测试封禁")
    print(result)
    
    # 测试设备封禁
    print("\n测试设备封禁:")
    test_fingerprint = hashlib.sha256(b"test_device").hexdigest()
    result = countermeasure.ban_device(test_fingerprint, reason="测试封禁")
    print(result)
    
    # 测试获取封禁列表
    print("\n测试获取封禁列表:")
    result = countermeasure.get_ban_list()
    print(json.dumps(result, indent=2))
    
    # 测试解除封禁
    print("\n测试解除封禁:")
    result = countermeasure.remove_ban(ip="192.168.1.100", device_fingerprint=test_fingerprint)
    print(result)
