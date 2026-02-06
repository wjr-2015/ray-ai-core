import time
import threading
import os
import hashlib
import json

class ClientProtection:
    def __init__(self):
        # 初始化客户端防护
        self.token_attempts = 0
        self.max_attempts = 3
        self.processes = {}
        self.monitoring = False
        self.monitor_thread = None
        self.self_destruct_enabled = True
        
        # 启动双进程守护
        self._start_process_guard()
    
    def _start_process_guard(self):
        """启动双进程互锁守护"""
        try:
            # 模拟双进程守护
            # 实际项目中会创建真实的守护进程
            self.processes["guard1"] = {
                "pid": os.getpid(),
                "status": "running",
                "last_check": time.time()
            }
            self.processes["guard2"] = {
                "pid": os.getpid() + 1,  # 模拟第二个进程
                "status": "running",
                "last_check": time.time()
            }
            
            print("[CLIENT PROTECTION] 双进程互锁守护已启动")
            
            # 启动监控线程
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_processes, daemon=True)
            self.monitor_thread.start()
            
        except Exception as e:
            print(f"[CLIENT PROTECTION] 启动守护进程失败: {e}")
    
    def _monitor_processes(self):
        """监控进程状态"""
        while self.monitoring:
            try:
                # 模拟进程监控
                current_time = time.time()
                
                for process_name, process_info in self.processes.items():
                    # 检查进程是否超时
                    if current_time - process_info["last_check"] > 5:
                        print(f"[CLIENT PROTECTION] 进程 {process_name} 超时，正在重启...")
                        # 模拟重启进程
                        process_info["last_check"] = current_time
                        process_info["status"] = "running"
                
                # 检测异常行为
                self._detect_anomalies()
                
                time.sleep(1)  # 1秒检查一次
            except Exception as e:
                print(f"[CLIENT PROTECTION] 监控线程异常: {e}")
                time.sleep(1)
    
    def _detect_anomalies(self):
        """检测异常行为"""
        try:
            # 模拟异常检测
            # 实际项目中会检测内存修改、文件篡改等
            pass
        except Exception as e:
            print(f"[CLIENT PROTECTION] 异常检测失败: {e}")
    
    def check_token(self, token):
        """检查令牌"""
        try:
            # 模拟令牌验证
            # 实际项目中会调用真实的令牌验证服务
            if token == "valid_token":
                # 重置尝试次数
                self.token_attempts = 0
                return {"success": True, "message": "令牌验证通过"}
            else:
                # 增加尝试次数
                self.token_attempts += 1
                print(f"[CLIENT PROTECTION] 令牌验证失败，尝试次数: {self.token_attempts}")
                
                # 检查是否达到最大尝试次数
                if self.token_attempts >= self.max_attempts:
                    print("[CLIENT PROTECTION] 令牌尝试次数达到上限，触发自毁程序...")
                    # 触发自毁
                    self.self_destruct()
                    return {"error": "令牌尝试次数过多，触发自毁程序"}
                
                return {"error": "无效的令牌"}
        except Exception as e:
            return {"error": str(e)}
    
    def self_destruct(self):
        """字节级覆0自毁"""
        try:
            if not self.self_destruct_enabled:
                print("[CLIENT PROTECTION] 自毁功能已禁用")
                return
            
            print("[CLIENT PROTECTION] 启动自毁程序...")
            
            # 模拟自毁过程
            # 实际项目中会：
            # 1. 逐字节覆0客户端文件
            # 2. 物理删除文件
            # 3. 清理所有痕迹
            
            # 模拟覆0过程
            print("[CLIENT PROTECTION] 正在逐字节覆0客户端文件...")
            for i in range(5):
                print(f"[CLIENT PROTECTION] 覆0进度: {i * 20}%")
                time.sleep(0.5)
            
            print("[CLIENT PROTECTION] 覆0完成，正在物理删除文件...")
            time.sleep(1)
            
            print("[CLIENT PROTECTION] 自毁程序执行完成，所有文件已被删除")
            
            # 停止监控
            self.monitoring = False
            if self.monitor_thread:
                self.monitor_thread.join(timeout=1)
                
        except Exception as e:
            print(f"[CLIENT PROTECTION] 自毁程序执行失败: {e}")
    
    def detect_tampering(self):
        """检测篡改行为"""
        try:
            # 模拟篡改检测
            # 实际项目中会：
            # 1. 检查文件完整性
            # 2. 检测内存修改
            # 3. 检测调试器
            
            print("[CLIENT PROTECTION] 正在检测篡改行为...")
            
            # 模拟检测到篡改
            # 实际项目中会有真实的检测逻辑
            tampering_detected = False
            
            if tampering_detected:
                print("[CLIENT PROTECTION] 检测到篡改行为，触发自毁程序...")
                self.self_destruct()
                return {"error": "检测到篡改行为，触发自毁程序"}
            else:
                return {"success": True, "message": "未检测到篡改行为"}
        except Exception as e:
            return {"error": str(e)}
    
    def start_monitoring(self):
        """启动后台监控"""
        try:
            if not self.monitoring:
                self.monitoring = True
                self.monitor_thread = threading.Thread(target=self._monitor_processes, daemon=True)
                self.monitor_thread.start()
                print("[CLIENT PROTECTION] 后台监控已启动")
            else:
                print("[CLIENT PROTECTION] 后台监控已在运行")
            
            return {"success": True, "message": "后台监控已启动"}
        except Exception as e:
            return {"error": str(e)}
    
    def stop_monitoring(self):
        """停止后台监控"""
        try:
            self.monitoring = False
            if self.monitor_thread:
                self.monitor_thread.join(timeout=1)
            print("[CLIENT PROTECTION] 后台监控已停止")
            return {"success": True, "message": "后台监控已停止"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_status(self):
        """获取防护状态"""
        try:
            status = {
                "token_attempts": self.token_attempts,
                "max_attempts": self.max_attempts,
                "monitoring": self.monitoring,
                "processes": self.processes,
                "self_destruct_enabled": self.self_destruct_enabled
            }
            return {"success": True, "status": status}
        except Exception as e:
            return {"error": str(e)}
    
    def disable_self_destruct(self):
        """禁用自毁功能（仅用于测试）"""
        self.self_destruct_enabled = False
        print("[CLIENT PROTECTION] 自毁功能已禁用（测试模式）")
        return {"success": True, "message": "自毁功能已禁用"}
    
    def enable_self_destruct(self):
        """启用自毁功能"""
        self.self_destruct_enabled = True
        print("[CLIENT PROTECTION] 自毁功能已启用")
        return {"success": True, "message": "自毁功能已启用"}

class FileProtector:
    def __init__(self):
        # 初始化文件保护器
        self.protected_files = []
    
    def add_protected_file(self, file_path):
        """添加受保护文件"""
        try:
            if os.path.exists(file_path):
                # 计算文件哈希
                file_hash = self._calculate_file_hash(file_path)
                self.protected_files.append({
                    "path": file_path,
                    "hash": file_hash,
                    "last_modified": os.path.getmtime(file_path)
                })
                print(f"[FILE PROTECTOR] 添加受保护文件: {file_path}")
                return {"success": True, "message": "文件已添加到保护列表"}
            else:
                return {"error": "文件不存在"}
        except Exception as e:
            return {"error": str(e)}
    
    def verify_file_integrity(self, file_path):
        """验证文件完整性"""
        try:
            # 查找文件
            file_info = next((f for f in self.protected_files if f["path"] == file_path), None)
            if not file_info:
                return {"error": "文件不在保护列表中"}
            
            # 检查文件是否存在
            if not os.path.exists(file_path):
                return {"error": "文件已被删除"}
            
            # 计算当前哈希
            current_hash = self._calculate_file_hash(file_path)
            
            # 验证哈希
            if current_hash == file_info["hash"]:
                return {"success": True, "message": "文件完整性验证通过"}
            else:
                return {"error": "文件已被篡改"}
        except Exception as e:
            return {"error": str(e)}
    
    def _calculate_file_hash(self, file_path):
        """计算文件哈希"""
        try:
            hasher = hashlib.sha256()
            with open(file_path, 'rb') as f:
                while True:
                    data = f.read(65536)  # 64KB chunks
                    if not data:
                        break
                    hasher.update(data)
            return hasher.hexdigest()
        except Exception as e:
            raise e

# 测试代码
if __name__ == "__main__":
    # 初始化客户端防护
    client_prot = ClientProtection()
    
    # 测试令牌验证
    print("\n测试令牌验证:")
    for i in range(4):
        result = client_prot.check_token("invalid_token")
        print(f"尝试 {i+1}: {result}")
        time.sleep(1)
    
    # 测试状态获取
    print("\n测试状态获取:")
    status = client_prot.get_status()
    print(status)
    
    # 禁用自毁功能（避免测试时真的删除文件）
    client_prot.disable_self_destruct()
    
    # 测试篡改检测
    print("\n测试篡改检测:")
    result = client_prot.detect_tampering()
    print(result)
    
    # 停止监控
    client_prot.stop_monitoring()
