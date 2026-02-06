import time
import json
import os
import sys
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security.auth.auth_service import AuthService
from security.auth.root_id_generator import RootIDGenerator, KeyGenerator

class DeveloperMode:
    """低权限开发者模式，专属维护入口"""
    
    def __init__(self):
        """初始化开发者模式"""
        self.auth_service = AuthService()
        self.root_id_generator = RootIDGenerator()
        self.key_generator = KeyGenerator()
        self.log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "developer_mode.log")
        self.maintenance_password = "RAY-DEV-MAINTENANCE-2026"  # 示例维护口令，实际项目中应使用更安全的认证方式
        self.active_sessions = {}
        self.project_email = "Ray Development Team@Ray-AI.com"  # 项目专属联络邮箱
        
        print("[DEVELOPER MODE] 初始化低权限开发者模式")
        print("[DEVELOPER MODE] 权限范围: 仅应用层核心维护功能")
        print("[DEVELOPER MODE] 安全边界: 不触碰系统底层")
        print(f"[DEVELOPER MODE] 项目联络邮箱: {self.project_email}")
    
    def authenticate(self, password, hardware_fingerprint):
        """开发者模式认证"""
        try:
            # 验证维护口令
            if password != self.maintenance_password:
                self._log_action("authentication_failed", f"无效的维护口令")
                return {"error": "无效的维护口令"}
            
            # 生成会话ID
            session_id = f"DEV-SESSION-{int(time.time())}-{hardware_fingerprint[:8]}"
            self.active_sessions[session_id] = {
                "hardware_fingerprint": hardware_fingerprint,
                "created_at": time.time(),
                "last_activity": time.time(),
                "status": "active"
            }
            
            self._log_action("authentication_success", f"开发者模式认证成功，会话ID: {session_id}")
            
            return {
                "success": True,
                "session_id": session_id,
                "message": "开发者模式认证成功",
                "expires_at": time.time() + 3600  # 1小时过期
            }
        except Exception as e:
            return {"error": str(e)}
    
    def validate_session(self, session_id, hardware_fingerprint):
        """验证会话"""
        try:
            session = self.active_sessions.get(session_id)
            if not session:
                return {"error": "会话不存在"}
            
            if session["status"] != "active":
                return {"error": "会话已失效"}
            
            if session["hardware_fingerprint"] != hardware_fingerprint:
                return {"error": "硬件指纹不匹配"}
            
            if time.time() - session["created_at"] > 3600:
                session["status"] = "expired"
                return {"error": "会话已过期"}
            
            # 更新最后活动时间
            session["last_activity"] = time.time()
            
            return {"success": True}
        except Exception as e:
            return {"error": str(e)}
    
    def end_session(self, session_id):
        """结束会话"""
        try:
            session = self.active_sessions.get(session_id)
            if not session:
                return {"error": "会话不存在"}
            
            session["status"] = "ended"
            session["ended_at"] = time.time()
            
            self._log_action("session_ended", f"开发者模式会话结束，会话ID: {session_id}")
            
            return {"success": True, "message": "会话已结束"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_keys(self, session_id, hardware_fingerprint):
        """查看当前有效密钥"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 获取所有令牌
            tokens = self.auth_service.get_all_tokens()
            
            self._log_action("get_keys", f"查看当前有效密钥，会话ID: {session_id}")
            
            return tokens
        except Exception as e:
            return {"error": str(e)}
    
    def regenerate_key(self, session_id, hardware_fingerprint, token_id=None):
        """重新生成密钥"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 检查令牌数量限制
            tokens = self.auth_service.get_all_tokens()
            if tokens.get("active_tokens", 0) >= self.auth_service.max_tokens:
                return {"error": "令牌数量已达到上限"}
            
            # 生成新密钥
            key_result = self.key_generator.generate_key()
            new_api_key = key_result["api_key"]
            
            if token_id:
                # 替换现有令牌
                if token_id not in self.auth_service.tokens:
                    return {"error": "令牌不存在"}
                
                old_token = self.auth_service.tokens[token_id]
                old_api_key = old_token["token_secret"]
                
                # 更新令牌信息
                self.auth_service.tokens[token_id] = {
                    "token_secret": new_api_key,
                    "root_id": key_result["root_id"],
                    "transformed_id": key_result["transformed_id"],
                    "hash_value": key_result["hash_value"],
                    "hardware_fingerprint": old_token.get("hardware_fingerprint"),
                    "created_at": time.time(),
                    "last_used": None,
                    "status": "active",
                    "permissions": old_token.get("permissions", []),
                    "device_info": old_token.get("device_info", {})
                }
                
                action = "regenerate_key_existing"
                message = f"重新生成现有密钥，令牌ID: {token_id}"
            else:
                # 创建新令牌
                new_token_id = f"RAY-TOKEN-{len(self.auth_service.tokens) + 1:02d}"
                self.auth_service.tokens[new_token_id] = {
                    "token_secret": new_api_key,
                    "root_id": key_result["root_id"],
                    "transformed_id": key_result["transformed_id"],
                    "hash_value": key_result["hash_value"],
                    "hardware_fingerprint": None,
                    "created_at": time.time(),
                    "last_used": None,
                    "status": "active",
                    "permissions": ["llm.generate", "llm.answer", "llm.summarize", "model.dispatch", "llm.create", "llm.reason", "multimodal.process", "system.validate", "system.harden"],
                    "device_info": {}
                }
                
                token_id = new_token_id
                action = "regenerate_key_new"
                message = f"生成新密钥，令牌ID: {new_token_id}"
            
            self._log_action(action, message)
            
            return {
                "success": True,
                "token_id": token_id,
                "api_key": new_api_key,
                "root_id": key_result["root_id"],
                "message": message
            }
        except Exception as e:
            return {"error": str(e)}
    
    def generate_root_id(self, session_id, hardware_fingerprint):
        """生成新的根ID"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 生成新的根ID
            root_id = self.root_id_generator.generate_root_id()
            
            self._log_action("generate_root_id", f"生成新的根ID: {root_id}")
            
            return {
                "success": True,
                "root_id": root_id,
                "message": "根ID生成成功"
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_authorization_whitelist(self, session_id, hardware_fingerprint):
        """查看授权白名单"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 获取所有活跃令牌作为授权白名单
            tokens = self.auth_service.get_all_tokens()
            whitelist = [
                {
                    "token_id": token["token_id"],
                    "token_secret": token["token_secret"],
                    "root_id": token.get("root_id"),
                    "hardware_fingerprint": token["hardware_fingerprint"],
                    "status": token["status"]
                }
                for token in tokens.get("tokens", [])
                if token["status"] == "active"
            ]
            
            self._log_action("get_authorization_whitelist", "查看授权白名单")
            
            return {
                "success": True,
                "whitelist": whitelist,
                "total_items": len(whitelist)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def blacklist_key(self, session_id, hardware_fingerprint, token_id):
        """拉黑密钥"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 检查令牌是否存在
            if token_id not in self.auth_service.tokens:
                return {"error": "令牌不存在"}
            
            # 拉黑令牌（设置为无效）
            self.auth_service.tokens[token_id]["status"] = "revoked"
            
            self._log_action("blacklist_key", f"拉黑密钥，令牌ID: {token_id}")
            
            return {
                "success": True,
                "token_id": token_id,
                "message": "密钥已拉黑"
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_logs(self, session_id, hardware_fingerprint, limit=100):
        """查看操作日志"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 读取日志文件
            logs = []
            if os.path.exists(self.log_file):
                with open(self.log_file, "r", encoding="utf-8") as f:
                    lines = f.readlines()[-limit:]
                    for line in lines:
                        try:
                            log_entry = json.loads(line.strip())
                            logs.append(log_entry)
                        except json.JSONDecodeError:
                            pass
            
            self._log_action("get_logs", f"查看操作日志，限制: {limit}")
            
            return {
                "success": True,
                "logs": logs,
                "total_logs": len(logs)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _log_action(self, action, details):
        """记录操作日志"""
        try:
            log_entry = {
                "timestamp": time.time(),
                "datetime": datetime.now().isoformat(),
                "action": action,
                "details": details,
                "module": "developer_mode"
            }
            
            # 写入日志文件
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
            
            print(f"[DEVELOPER MODE LOG] {action}: {details}")
        except Exception:
            pass
    
    def get_security_status(self, session_id, hardware_fingerprint):
        """获取安全状态"""
        try:
            # 验证会话
            session_valid = self.validate_session(session_id, hardware_fingerprint)
            if "error" in session_valid:
                return session_valid
            
            # 获取安全状态
            tokens = self.auth_service.get_all_tokens()
            active_tokens = tokens.get("active_tokens", 0)
            blacklisted_tokens = tokens.get("blacklisted_tokens", [])
            
            security_status = {
                "active_tokens": active_tokens,
                "max_tokens": self.auth_service.max_tokens,
                "blacklisted_tokens": blacklisted_tokens,
                "developer_mode_sessions": len([s for s in self.active_sessions.values() if s["status"] == "active"]),
                "last_security_check": time.time()
            }
            
            self._log_action("get_security_status", "获取安全状态")
            
            return {
                "success": True,
                "security_status": security_status
            }
        except Exception as e:
            return {"error": str(e)}
    
    def exit(self, session_id):
        """退出开发者模式"""
        try:
            # 结束会话
            if session_id in self.active_sessions:
                self.end_session(session_id)
            
            self._log_action("exit_developer_mode", f"退出开发者模式，会话ID: {session_id}")
            
            return {
                "success": True,
                "message": "已退出开发者模式，所有会话已结束"
            }
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    print("测试低权限开发者模式")
    print("=" * 50)
    
    developer_mode = DeveloperMode()
    
    # 模拟硬件指纹
    hardware_fingerprint = "test-hardware-fingerprint"
    
    # 测试认证
    auth_result = developer_mode.authenticate("RAY-DEV-MAINTENANCE-2026", hardware_fingerprint)
    print("认证结果:", auth_result)
    
    if "session_id" in auth_result:
        session_id = auth_result["session_id"]
        
        # 测试获取密钥
        keys_result = developer_mode.get_keys(session_id, hardware_fingerprint)
        print("\n获取密钥:", keys_result)
        
        # 测试重新生成密钥
        regenerate_result = developer_mode.regenerate_key(session_id, hardware_fingerprint)
        print("\n重新生成密钥:", regenerate_result)
        
        # 测试生成根ID
        root_id_result = developer_mode.generate_root_id(session_id, hardware_fingerprint)
        print("\n生成根ID:", root_id_result)
        
        # 测试获取授权白名单
        whitelist_result = developer_mode.get_authorization_whitelist(session_id, hardware_fingerprint)
        print("\n获取授权白名单:", whitelist_result)
        
        # 测试获取安全状态
        security_result = developer_mode.get_security_status(session_id, hardware_fingerprint)
        print("\n获取安全状态:", security_result)
        
        # 测试退出
        exit_result = developer_mode.exit(session_id)
        print("\n退出开发者模式:", exit_result)
    
    print("\n测试完成")
