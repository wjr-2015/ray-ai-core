import time
import threading
import random
import json

class NetworkProtection:
    def __init__(self):
        # 初始化网络防护
        self.firewall_rules = {}
        self.open_ports = set()
        self.port_monitors = {}
        self.traffic_baseline = {}
        self.concurrent_connections = 0
        self.max_connections = 5
        self.queue_size = 0
        self.max_queue = 10
        self.lock = threading.Lock()
        self.monitoring = False
        self.monitor_thread = None
        
        # 初始化防火墙规则
        self._initialize_firewall()
        # 启动端口监控
        self._start_port_monitoring()
    
    def _initialize_firewall(self):
        """初始化防火墙规则"""
        # 定义最小化开放端口
        # 实际项目中会根据需要配置
        self.open_ports = {
            5000,  # API服务端口
            8080,  # 监控端口
            9090   # 管理端口
        }
        
        # 初始化防火墙规则
        for port in self.open_ports:
            self.firewall_rules[port] = {
                "status": "open",
                "protocol": "tcp",
                "allowed_ips": ["127.0.0.1"],  # 仅允许本地访问
                "max_connections": 10,
                "traffic_threshold": 15  # 流量波动阈值
            }
        
        print("[NETWORK PROTECTION] 防火墙初始化完成，开放端口:", self.open_ports)
    
    def _start_port_monitoring(self):
        """启动端口监控"""
        try:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_ports, daemon=True)
            self.monitor_thread.start()
            print("[NETWORK PROTECTION] 端口监控已启动")
        except Exception as e:
            print(f"[NETWORK PROTECTION] 启动端口监控失败: {e}")
    
    def _monitor_ports(self):
        """监控端口状态"""
        while self.monitoring:
            try:
                # 模拟端口监控
                for port in self.open_ports:
                    self._check_port_traffic(port)
                
                time.sleep(1)  # 1秒检查一次
            except Exception as e:
                print(f"[NETWORK PROTECTION] 监控线程异常: {e}")
                time.sleep(1)
    
    def _check_port_traffic(self, port):
        """检查端口流量"""
        try:
            # 模拟流量监控
            current_traffic = random.uniform(0, 100)
            
            # 初始化基线
            if port not in self.traffic_baseline:
                self.traffic_baseline[port] = current_traffic
                return
            
            # 计算流量波动
            baseline = self.traffic_baseline[port]
            fluctuation = abs(current_traffic - baseline) / baseline * 100 if baseline > 0 else 0
            
            # 检查流量波动
            if fluctuation > self.firewall_rules[port]["traffic_threshold"]:
                print(f"[NETWORK PROTECTION] 端口 {port} 流量波动超过阈值: {fluctuation:.2f}%")
                # 触发端口熔断
                self._fuse_port(port)
            
            # 更新基线（平滑更新）
            self.traffic_baseline[port] = baseline * 0.9 + current_traffic * 0.1
            
        except Exception as e:
            print(f"[NETWORK PROTECTION] 检查端口流量失败: {e}")
    
    def _fuse_port(self, port):
        """端口熔断"""
        try:
            print(f"[NETWORK PROTECTION] 端口 {port} 触发熔断，正在关闭...")
            
            # 模拟端口关闭
            # 实际项目中会：
            # 1. 关闭端口
            # 2. 更新防火墙规则
            # 3. 通知相关系统
            
            # 从开放端口中移除
            if port in self.open_ports:
                self.open_ports.remove(port)
            
            # 更新防火墙规则
            if port in self.firewall_rules:
                self.firewall_rules[port]["status"] = "closed"
            
            print(f"[NETWORK PROTECTION] 端口 {port} 已熔断关闭")
            
        except Exception as e:
            print(f"[NETWORK PROTECTION] 端口熔断失败: {e}")
    
    def check_connection(self, ip, port):
        """检查连接"""
        try:
            # 检查端口是否开放
            if port not in self.open_ports:
                return {"error": "端口未开放"}
            
            # 检查并发限制
            if not self._check_concurrent_limit():
                return {"error": "并发连接数超过限制"}
            
            # 检查IP是否被拉黑
            if self._is_ip_banned(ip):
                return {"error": "IP已被拉黑"}
            
            # 检查批量重试
            if self._is_batch_retry(ip):
                self._ban_ip(ip, reason="批量重试")
                return {"error": "检测到批量重试，IP已被拉黑"}
            
            # 模拟连接成功
            print(f"[NETWORK PROTECTION] 连接检查通过: {ip}:{port}")
            
            return {"success": True, "message": "连接检查通过"}
        except Exception as e:
            return {"error": str(e)}
    
    def _check_concurrent_limit(self):
        """检查并发限制"""
        with self.lock:
            if self.concurrent_connections >= self.max_connections:
                if self.queue_size >= self.max_queue:
                    return False
                self.queue_size += 1
                return True
            else:
                self.concurrent_connections += 1
                return True
    
    def _release_connection(self):
        """释放连接"""
        with self.lock:
            if self.queue_size > 0:
                self.queue_size -= 1
            elif self.concurrent_connections > 0:
                self.concurrent_connections -= 1
    
    def _is_ip_banned(self, ip):
        """检查IP是否被拉黑"""
        # 模拟IP拉黑检查
        # 实际项目中会从黑名单中检查
        banned_ips = set()  # 实际项目中会有真实的黑名单
        return ip in banned_ips
    
    def _is_batch_retry(self, ip):
        """检查是否批量重试"""
        # 模拟批量重试检测
        # 实际项目中会检测IP的重试频率
        return False
    
    def _ban_ip(self, ip, reason="未知"):
        """拉黑IP"""
        try:
            print(f"[NETWORK PROTECTION] 拉黑IP: {ip}, 原因: {reason}")
            # 实际项目中会：
            # 1. 添加到黑名单
            # 2. 更新防火墙规则
            # 3. 通知相关系统
        except Exception as e:
            print(f"[NETWORK PROTECTION] 拉黑IP失败: {e}")
    
    def add_firewall_rule(self, port, protocol="tcp", allowed_ips=None, max_connections=10):
        """添加防火墙规则"""
        try:
            self.firewall_rules[port] = {
                "status": "open",
                "protocol": protocol,
                "allowed_ips": allowed_ips or ["127.0.0.1"],
                "max_connections": max_connections,
                "traffic_threshold": 15
            }
            self.open_ports.add(port)
            print(f"[NETWORK PROTECTION] 添加防火墙规则: 端口 {port}")
            return {"success": True, "message": "防火墙规则已添加"}
        except Exception as e:
            return {"error": str(e)}
    
    def remove_firewall_rule(self, port):
        """移除防火墙规则"""
        try:
            if port in self.firewall_rules:
                del self.firewall_rules[port]
            if port in self.open_ports:
                self.open_ports.remove(port)
            print(f"[NETWORK PROTECTION] 移除防火墙规则: 端口 {port}")
            return {"success": True, "message": "防火墙规则已移除"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_firewall_status(self):
        """获取防火墙状态"""
        try:
            return {
                "success": True,
                "open_ports": list(self.open_ports),
                "firewall_rules": self.firewall_rules,
                "concurrent_connections": self.concurrent_connections,
                "queue_size": self.queue_size,
                "max_connections": self.max_connections,
                "max_queue": self.max_queue,
                "monitoring": self.monitoring
            }
        except Exception as e:
            return {"error": str(e)}
    
    def update_traffic_threshold(self, port, threshold):
        """更新流量阈值"""
        try:
            if port in self.firewall_rules:
                self.firewall_rules[port]["traffic_threshold"] = threshold
                print(f"[NETWORK PROTECTION] 更新端口 {port} 流量阈值: {threshold}%")
                return {"success": True, "message": "流量阈值已更新"}
            else:
                return {"error": "端口不存在"}
        except Exception as e:
            return {"error": str(e)}
    
    def start_monitoring(self):
        """启动监控"""
        try:
            if not self.monitoring:
                self.monitoring = True
                self.monitor_thread = threading.Thread(target=self._monitor_ports, daemon=True)
                self.monitor_thread.start()
                print("[NETWORK PROTECTION] 监控已启动")
            else:
                print("[NETWORK PROTECTION] 监控已在运行")
            return {"success": True, "message": "监控已启动"}
        except Exception as e:
            return {"error": str(e)}
    
    def stop_monitoring(self):
        """停止监控"""
        try:
            self.monitoring = False
            if self.monitor_thread:
                self.monitor_thread.join(timeout=1)
            print("[NETWORK PROTECTION] 监控已停止")
            return {"success": True, "message": "监控已停止"}
        except Exception as e:
            return {"error": str(e)}
    
    def simulate_attack(self, attack_type):
        """模拟攻击（用于测试）"""
        try:
            test_ip = "192.168.1.100"
            test_port = 5000
            
            print(f"[NETWORK PROTECTION] 模拟攻击类型: {attack_type}")
            
            if attack_type == "ddos":
                # 模拟DDoS攻击
                print("[NETWORK PROTECTION] 模拟DDoS攻击，大量并发连接...")
                for i in range(20):  # 超过最大连接数
                    result = self.check_connection(test_ip, test_port)
                    print(f"连接 {i+1}: {result}")
                    time.sleep(0.1)
            
            elif attack_type == "port_scan":
                # 模拟端口扫描
                print("[NETWORK PROTECTION] 模拟端口扫描...")
                for port in range(4990, 5010):
                    result = self.check_connection(test_ip, port)
                    print(f"端口 {port}: {result}")
                    time.sleep(0.1)
            
            elif attack_type == "traffic_spike":
                # 模拟流量波动
                print("[NETWORK PROTECTION] 模拟流量波动...")
                # 手动设置流量基线和当前流量
                if test_port in self.traffic_baseline:
                    original_baseline = self.traffic_baseline[test_port]
                    self.traffic_baseline[test_port] = 10  # 低基线
                    # 模拟高流量
                    current_traffic = 100
                    fluctuation = abs(current_traffic - self.traffic_baseline[test_port]) / self.traffic_baseline[test_port] * 100
                    print(f"流量波动: {fluctuation:.2f}%")
                    if fluctuation > self.firewall_rules[test_port]["traffic_threshold"]:
                        self._fuse_port(test_port)
                    # 恢复基线
                    self.traffic_baseline[test_port] = original_baseline
            
            else:
                return {"error": "未知的攻击类型"}
            
            return {"success": True, "message": f"模拟攻击 {attack_type} 执行完成"}
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    network_prot = NetworkProtection()
    
    # 测试防火墙状态
    print("\n测试防火墙状态:")
    status = network_prot.get_firewall_status()
    print(json.dumps(status, indent=2))
    
    # 测试连接检查
    print("\n测试连接检查:")
    for i in range(10):
        result = network_prot.check_connection("192.168.1.1", 5000)
        print(f"连接 {i+1}: {result}")
    
    # 测试流量波动
    print("\n测试流量波动:")
    result = network_prot.simulate_attack("traffic_spike")
    print(result)
    
    # 测试DDoS攻击
    print("\n测试DDoS攻击:")
    result = network_prot.simulate_attack("ddos")
    print(result)
    
    # 测试端口扫描
    print("\n测试端口扫描:")
    result = network_prot.simulate_attack("port_scan")
    print(result)
    
    # 停止监控
    network_prot.stop_monitoring()
