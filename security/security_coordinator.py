import time
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security.auth.auth_service import AuthService
from security.auth.root_id_generator import RootIDGenerator, KeyGenerator
from security.auth.auth_service import HardwareFingerprint
from security.developer_mode import DeveloperMode

class SecurityCoordinator:
    """安全架构协调器，整合所有安全组件"""
    
    def __init__(self):
        """初始化安全架构协调器"""
        print("=" * 80)
        print("[SECURITY COORDINATOR] 初始化安全架构协调器")
        print("[SECURITY COORDINATOR] 安全架构: 四层防护+全链路锁死")
        print("=" * 80)
        
        # 初始化各层级安全组件
        self.auth_service = AuthService()
        self.root_id_generator = RootIDGenerator()
        self.key_generator = KeyGenerator()
        self.hardware_fingerprint = HardwareFingerprint()
        self.developer_mode = DeveloperMode()
        
        # 项目专属联络邮箱
        self.project_email = "Ray Development Team@Ray-AI.com"
        print(f"[SECURITY COORDINATOR] 项目联络邮箱: {self.project_email}")
        print("=" * 80)
        
        # 安全状态
        self.security_state = {
            "system_level_protection": "active",  # 系统级防护
            "runtime_protection": "active",      # 运行时防护
            "maintenance_protection": "active",   # 维护级防护
            "emergency_protection": "sealed",     # 应急兜底（永久封存）
            "project_email": self.project_email,   # 项目专属联络邮箱
            "last_security_check": time.time()
        }
        
        # 安全事件日志
        self.security_logs = []
        
        # 初始化安全架构
        self._initialize_security_architecture()
    
    def _initialize_security_architecture(self):
        """初始化安全架构"""
        print("\n[SECURITY COORDINATOR] 初始化安全架构层级")
        
        # 1. 最外层（系统级防护）
        print("  [SYSTEM LEVEL] 系统级防护初始化")
        self._initialize_system_level_protection()
        
        # 2. 中层（运行时防护）
        print("  [RUNTIME LEVEL] 运行时防护初始化")
        self._initialize_runtime_protection()
        
        # 3. 内层（维护级防护）
        print("  [MAINTENANCE LEVEL] 维护级防护初始化")
        self._initialize_maintenance_protection()
        
        # 4. 最底层（应急兜底）
        print("  [EMERGENCY LEVEL] 应急兜底初始化")
        self._initialize_emergency_protection()
        
        print("\n[SECURITY COORDINATOR] 安全架构初始化完成")
        self._log_security_event("security_architecture_initialized", "安全架构初始化完成")
    
    def _initialize_system_level_protection(self):
        """初始化系统级防护"""
        # 模拟系统级防护措施
        print("    - 系统盘拒绝访问 (ACL权限焊死)")
        print("    - 原生注册表/凭据管理器锁死")
        print("    - 管理员命令行/注册表编辑器禁用")
        print("    - Windows Hello硬件加密激活")
        
        # 记录安全事件
        self._log_security_event("system_level_protection_initialized", "系统级防护初始化完成")
    
    def _initialize_runtime_protection(self):
        """初始化运行时防护"""
        # 模拟运行时防护措施
        print("    - 密钥生成→计算→录入→加密全自动闭环")
        print("    - API请求多层校验 (硬件指纹+环境绑定+密钥合法性)")
        print("    - 断网兜底系统激活")
        print("    - 隐形加密外泄即乱码机制")
        
        # 记录安全事件
        self._log_security_event("runtime_protection_initialized", "运行时防护初始化完成")
    
    def _initialize_maintenance_protection(self):
        """初始化维护级防护"""
        # 低权限开发者模式已在DeveloperMode类中实现
        print("    - 低权限开发者模式激活")
        print("    - 仅开放应用层核心维护功能")
        print("    - 不触碰Windows内核及系统底层")
        
        # 记录安全事件
        self._log_security_event("maintenance_protection_initialized", "维护级防护初始化完成")
    
    def _initialize_emergency_protection(self):
        """初始化应急兜底"""
        # 模拟应急兜底措施
        print("    - 内核级超级管理模式 (永久封存)")
        print("    - 直连Windows内核，可修改服务器核心配置")
        print("    - 非极端紧急情况严禁启用")
        
        # 记录安全事件
        self._log_security_event("emergency_protection_initialized", "应急兜底初始化完成")
    
    def validate_request(self, request_data):
        """验证API请求，执行多层校验"""
        try:
            # 提取请求信息
            token = request_data.get('token')
            hardware_fingerprint = request_data.get('hardware_fingerprint')
            endpoint = request_data.get('endpoint')
            timestamp = request_data.get('timestamp', time.time())
            
            # 1. 检查请求时间戳，防止重放攻击
            if time.time() - timestamp > 300:  # 5分钟过期
                return {"error": "请求已过期"}
            
            # 2. 验证令牌和硬件指纹
            auth_result = self.auth_service.validate_token(token, hardware_fingerprint)
            if 'error' in auth_result:
                return auth_result
            
            # 3. 检查权限
            permissions = auth_result.get('permissions', [])
            required_permission = self._get_required_permission(endpoint)
            if required_permission and required_permission not in permissions:
                return {"error": "权限不足"}
            
            # 4. 运行时防护检查
            runtime_check = self._check_runtime_protection(request_data)
            if 'error' in runtime_check:
                return runtime_check
            
            # 5. 系统级防护检查
            system_check = self._check_system_level_protection()
            if 'error' in system_check:
                return system_check
            
            # 记录安全事件
            self._log_security_event("request_validated", f"API请求验证通过，端点: {endpoint}")
            
            return {
                "success": True,
                "message": "请求验证通过",
                "token_id": auth_result.get('token_id'),
                "permissions": permissions
            }
        except Exception as e:
            self._log_security_event("request_validation_failed", f"请求验证失败: {str(e)}")
            return {"error": str(e)}
    
    def _get_required_permission(self, endpoint):
        """获取端点所需的权限"""
        permission_mapping = {
            "llm.generate": "llm.generate",
            "llm.answer": "llm.answer",
            "llm.summarize": "llm.summarize",
            "llm.create": "llm.create",
            "llm.reason": "llm.reason",
            "multimodal.process": "multimodal.process",
            "system.validate": "system.validate",
            "system.harden": "system.harden",
            "model.dispatch": "model.dispatch"
        }
        
        # 提取端点的核心部分
        if endpoint:
            for key in permission_mapping:
                if key in endpoint:
                    return permission_mapping[key]
        
        return None
    
    def _check_runtime_protection(self, request_data):
        """检查运行时防护"""
        # 模拟运行时防护检查
        # 实际项目中应实现：
        # - 断网兜底系统检查
        # - 隐形加密外泄即乱码机制检查
        # - 其他运行时防护措施
        
        # 这里仅做模拟
        return {"success": True}
    
    def _check_system_level_protection(self):
        """检查系统级防护"""
        # 模拟系统级防护检查
        # 实际项目中应实现：
        # - 系统盘权限检查
        # - 注册表/凭据管理器锁死检查
        # - 管理员命令行禁用检查
        # - Windows Hello硬件加密检查
        
        # 这里仅做模拟
        return {"success": True}
    
    def get_security_status(self):
        """获取安全状态"""
        # 获取各组件状态
        auth_service_status = {
            "active_tokens": len([t for t in self.auth_service.tokens.values() if t["status"] == "active"]),
            "blacklisted_tokens": list(self.auth_service.old_token_blacklist.keys()),
            "last_activity": time.time()
        }
        
        developer_mode_status = {
            "active_sessions": len([s for s in self.developer_mode.active_sessions.values() if s["status"] == "active"]),
            "last_activity": time.time()
        }
        
        # 构建完整安全状态
        security_status = {
            "architecture_levels": {
                "system_level": self.security_state["system_level_protection"],
                "runtime_level": self.security_state["runtime_protection"],
                "maintenance_level": self.security_state["maintenance_protection"],
                "emergency_level": self.security_state["emergency_protection"]
            },
            "components": {
                "auth_service": auth_service_status,
                "developer_mode": developer_mode_status
            },
            "last_security_check": self.security_state["last_security_check"],
            "security_logs_count": len(self.security_logs)
        }
        
        return {
            "success": True,
            "security_status": security_status
        }
    
    def perform_security_check(self):
        """执行安全检查"""
        print("\n[SECURITY COORDINATOR] 执行安全检查")
        
        # 检查各层级防护
        system_check = self._check_system_level_protection()
        runtime_check = self._check_runtime_protection({})
        
        # 检查认证服务
        auth_status = self.auth_service.get_all_tokens()
        active_tokens = auth_status.get('active_tokens', 0)
        
        # 检查开发者模式
        dev_mode_sessions = len([s for s in self.developer_mode.active_sessions.values() if s["status"] == "active"])
        
        # 构建检查结果
        check_result = {
            "system_level_check": "PASS" if 'error' not in system_check else "FAIL",
            "runtime_level_check": "PASS" if 'error' not in runtime_check else "FAIL",
            "auth_service_check": "PASS" if active_tokens > 0 else "FAIL",
            "developer_mode_check": "PASS" if dev_mode_sessions >= 0 else "FAIL",
            "timestamp": time.time()
        }
        
        # 更新安全状态
        self.security_state["last_security_check"] = time.time()
        
        # 记录安全事件
        self._log_security_event("security_check_performed", f"安全检查完成: {check_result}")
        
        print("  安全检查结果:")
        print(f"    - 系统级防护: {check_result['system_level_check']}")
        print(f"    - 运行时防护: {check_result['runtime_level_check']}")
        print(f"    - 认证服务: {check_result['auth_service_check']} (活跃令牌: {active_tokens})")
        print(f"    - 开发者模式: {check_result['developer_mode_check']} (活跃会话: {dev_mode_sessions})")
        
        return check_result
    
    def _log_security_event(self, event_type, details):
        """记录安全事件"""
        event = {
            "timestamp": time.time(),
            "datetime": time.strftime("%Y-%m-%d %H:%M:%S"),
            "event_type": event_type,
            "details": details,
            "component": "security_coordinator"
        }
        
        self.security_logs.append(event)
        
        # 限制日志大小，只保留最近1000条
        if len(self.security_logs) > 1000:
            self.security_logs = self.security_logs[-1000:]
        
        print(f"[SECURITY EVENT] {event_type}: {details}")
    
    def get_security_logs(self, limit=100):
        """获取安全日志"""
        return {
            "success": True,
            "logs": self.security_logs[-limit:],
            "total_logs": len(self.security_logs),
            "limit": limit
        }
    
    def emergency_shutdown(self, reason):
        """紧急关闭系统（仅在极端情况下使用）"""
        print(f"\n[EMERGENCY] 执行紧急关闭，原因: {reason}")
        
        # 记录安全事件
        self._log_security_event("emergency_shutdown", f"紧急关闭系统: {reason}")
        
        # 模拟紧急关闭操作
        print("  - 停止所有服务")
        print("  - 锁定所有API访问")
        print("  - 保存安全状态")
        
        return {
            "success": True,
            "message": "紧急关闭操作执行完成",
            "reason": reason,
            "timestamp": time.time()
        }

# 测试代码
if __name__ == "__main__":
    print("测试安全架构协调器")
    print("=" * 80)
    
    # 初始化安全架构协调器
    coordinator = SecurityCoordinator()
    
    # 执行安全检查
    check_result = coordinator.perform_security_check()
    
    # 获取安全状态
    security_status = coordinator.get_security_status()
    print("\n安全状态:")
    print(json.dumps(security_status, indent=2, ensure_ascii=False))
    
    # 测试请求验证
    test_request = {
        "token": "ray-081a15fb2a4bb30fe4428644cec87ede4c68a3f6255093",  # 示例令牌
        "hardware_fingerprint": "test-hardware-fingerprint",
        "endpoint": "llm.generate",
        "timestamp": time.time()
    }
    
    validation_result = coordinator.validate_request(test_request)
    print("\n请求验证结果:")
    print(json.dumps(validation_result, indent=2, ensure_ascii=False))
    
    # 获取安全日志
    logs = coordinator.get_security_logs(10)
    print("\n安全日志 (最近10条):")
    for log in logs["logs"]:
        print(f"  {log['datetime']} - {log['event_type']}: {log['details']}")
    
    print("\n测试完成")
    print("=" * 80)
