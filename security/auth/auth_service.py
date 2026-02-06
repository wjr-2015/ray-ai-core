import time
import hashlib
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from security.auth.root_id_generator import KeyGenerator

class AuthService:
    def __init__(self):
        # 初始化授权服务
        self.tokens = {}
        self.max_tokens = 8
        self.token_attempts = {}
        self.max_attempts = 3
        self.key_generator = KeyGenerator()
        
        # 初始化旧密钥黑名单
        self.old_token_blacklist = {
            "ray-003": "初代弱口令",
            "ray-811082305102289053": "撞号中间版本"
        }
        
        # 模拟已生成的令牌
        self._initialize_tokens()
    
    def _initialize_tokens(self):
        """初始化令牌池"""
        # 生成8枚模拟令牌
        for i in range(1, self.max_tokens + 1):
            token_id = f"RAY-TOKEN-{i:02d}"
            # 使用新的密钥生成流程
            key_result = self.key_generator.generate_key()
            token_secret = key_result["api_key"]
            
            self.tokens[token_id] = {
                "token_secret": token_secret,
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
    
    def generate_token(self, hardware_fingerprint):
        """生成新令牌"""
        try:
            # 检查令牌数量限制
            active_tokens = [t for t in self.tokens.values() if t["status"] == "active"]
            if len(active_tokens) >= self.max_tokens:
                return {"error": "令牌数量已达到上限"}
            
            # 检查硬件指纹是否已绑定
            for token_id, token_info in self.tokens.items():
                if (token_info["hardware_fingerprint"] == hardware_fingerprint and 
                    token_info["status"] == "active"):
                    return {"error": "该设备已绑定令牌"}
            
            # 生成新令牌
            token_id = f"RAY-TOKEN-{len(active_tokens) + 1:02d}"
            # 使用新的密钥生成流程
            key_result = self.key_generator.generate_key()
            token_secret = key_result["api_key"]
            
            self.tokens[token_id] = {
                "token_secret": token_secret,
                "root_id": key_result["root_id"],
                "transformed_id": key_result["transformed_id"],
                "hash_value": key_result["hash_value"],
                "hardware_fingerprint": hardware_fingerprint,
                "created_at": time.time(),
                "last_used": None,
                "status": "active",
                "permissions": ["llm.generate", "llm.answer", "llm.summarize", "model.dispatch", "llm.create", "llm.reason", "multimodal.process", "system.validate", "system.harden"],
                "device_info": {}
            }
            
            return {
                "success": True,
                "token_id": token_id,
                "token_secret": token_secret,
                "hardware_fingerprint": hardware_fingerprint,
                "root_id": key_result["root_id"]
            }
        except Exception as e:
            return {"error": str(e)}
    
    def validate_token(self, token, hardware_fingerprint=None):
        """验证令牌"""
        try:
            # 1. 检查令牌是否在黑名单中
            if token in self.old_token_blacklist:
                return {"error": f"旧密钥已废弃: {self.old_token_blacklist[token]}"}
            
            # 2. 格式校验
            if not self.key_generator.validate_key(token):
                # 记录失败尝试
                self._record_failed_attempt(token)
                return {"error": "无效的令牌格式"}
            
            # 3. 查找令牌
            token_info = None
            token_id = None
            for tid, info in self.tokens.items():
                if info["token_secret"] == token:
                    token_info = info
                    token_id = tid
                    break
            
            if not token_info:
                # 记录失败尝试
                self._record_failed_attempt(token)
                return {"error": "令牌不存在"}
            
            # 4. 检查令牌状态
            if token_info["status"] != "active":
                return {"error": "令牌已失效"}
            
            # 5. 环境校验（硬件指纹绑定）
            if hardware_fingerprint:
                if not token_info["hardware_fingerprint"]:
                    return {"error": "令牌未绑定硬件"}
                if token_info["hardware_fingerprint"] != hardware_fingerprint:
                    return {"error": "硬件指纹不匹配"}
            elif token_info["hardware_fingerprint"]:
                return {"error": "需要提供硬件指纹"}
            
            # 6. 底层校验（模拟）
            if not self._validate_token_underlying(token, token_info):
                return {"error": "底层校验失败"}
            
            # 更新最后使用时间
            token_info["last_used"] = time.time()
            
            return {
                "success": True,
                "token_id": token_id,
                "permissions": token_info["permissions"],
                "device_fingerprint": token_info["hardware_fingerprint"],
                "root_id": token_info["root_id"]
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _validate_token_underlying(self, token, token_info):
        """底层校验（模拟）"""
        # 模拟底层校验，实际项目中可实现更复杂的校验逻辑
        # 这里只做简单的校验
        return True
    
    def bind_hardware(self, token, hardware_fingerprint, device_info=None):
        """绑定硬件指纹"""
        try:
            # 检查令牌是否在黑名单中
            if token in self.old_token_blacklist:
                return {"error": f"旧密钥已废弃: {self.old_token_blacklist[token]}"}
            
            # 格式校验
            if not self.key_generator.validate_key(token):
                return {"error": "无效的令牌格式"}
            
            # 查找令牌
            token_info = None
            token_id = None
            for tid, info in self.tokens.items():
                if info["token_secret"] == token:
                    token_info = info
                    token_id = tid
                    break
            
            if not token_info:
                return {"error": "令牌不存在"}
            
            # 检查令牌状态
            if token_info["status"] != "active":
                return {"error": "令牌已失效"}
            
            # 检查是否已绑定
            if token_info["hardware_fingerprint"]:
                return {"error": "令牌已绑定硬件"}
            
            # 绑定硬件
            token_info["hardware_fingerprint"] = hardware_fingerprint
            token_info["device_info"] = device_info or {}
            
            return {
                "success": True,
                "token_id": token_id,
                "hardware_fingerprint": hardware_fingerprint,
                "root_id": token_info["root_id"]
            }
        except Exception as e:
            return {"error": str(e)}
    
    def verify_hardware(self, token, hardware_fingerprint):
        """验证硬件指纹"""
        try:
            # 检查令牌是否在黑名单中
            if token in self.old_token_blacklist:
                return {"error": f"旧密钥已废弃: {self.old_token_blacklist[token]}"}
            
            # 格式校验
            if not self.key_generator.validate_key(token):
                return {"error": "无效的令牌格式"}
            
            # 查找令牌
            token_info = None
            for info in self.tokens.values():
                if info["token_secret"] == token:
                    token_info = info
                    break
            
            if not token_info:
                return {"error": "令牌不存在"}
            
            # 检查令牌状态
            if token_info["status"] != "active":
                return {"error": "令牌已失效"}
            
            # 验证硬件指纹
            if not token_info["hardware_fingerprint"]:
                return {"error": "令牌未绑定硬件"}
            if token_info["hardware_fingerprint"] != hardware_fingerprint:
                return {"error": "硬件指纹不匹配"}
            
            return {"success": True, "root_id": token_info["root_id"]}
        except Exception as e:
            return {"error": str(e)}
    
    def _record_failed_attempt(self, token):
        """记录失败尝试"""
        if token not in self.token_attempts:
            self.token_attempts[token] = {
                "attempts": 0,
                "last_attempt": time.time()
            }
        
        self.token_attempts[token]["attempts"] += 1
        self.token_attempts[token]["last_attempt"] = time.time()
        
        # 检查失败次数
        if self.token_attempts[token]["attempts"] >= self.max_attempts:
            # 触发安全措施
            print(f"[SECURITY] 令牌 {token[:10]}... 尝试次数过多，触发安全措施")
    
    def get_token_status(self, token_id):
        """获取令牌状态"""
        try:
            token_info = self.tokens.get(token_id)
            if not token_info:
                return {"error": "令牌不存在"}
            
            return {
                "success": True,
                "token_id": token_id,
                "status": token_info["status"],
                "hardware_fingerprint": token_info["hardware_fingerprint"],
                "created_at": token_info["created_at"],
                "last_used": token_info["last_used"],
                "permissions": token_info["permissions"],
                "root_id": token_info.get("root_id"),
                "token_secret": token_info["token_secret"][:30] + "..."  # 只返回部分密钥，保护安全
            }
        except Exception as e:
            return {"error": str(e)}
    
    def revoke_token(self, token_id):
        """撤销令牌"""
        try:
            if token_id not in self.tokens:
                return {"error": "令牌不存在"}
            
            self.tokens[token_id]["status"] = "revoked"
            
            return {
                "success": True,
                "token_id": token_id,
                "message": "令牌已撤销"
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_all_tokens(self):
        """获取所有令牌"""
        try:
            return {
                "success": True,
                "tokens": [
                    {
                        "token_id": token_id,
                        "status": info["status"],
                        "hardware_fingerprint": info["hardware_fingerprint"],
                        "created_at": info["created_at"],
                        "last_used": info["last_used"],
                        "root_id": info.get("root_id"),
                        "token_secret": info["token_secret"][:30] + "..."  # 只返回部分密钥，保护安全
                    }
                    for token_id, info in self.tokens.items()
                ],
                "total_tokens": len(self.tokens),
                "active_tokens": len([t for t in self.tokens.values() if t["status"] == "active"]),
                "blacklisted_tokens": list(self.old_token_blacklist.keys())
            }
        except Exception as e:
            return {"error": str(e)}

class HardwareFingerprint:
    def __init__(self):
        # 初始化硬件指纹服务
        pass
    
    def get_fingerprint(self):
        """获取设备硬件指纹"""
        try:
            # 模拟获取硬件指纹
            # 实际项目中会调用系统API获取真实的硬件信息
            cpu_id = "CPU-" + hashlib.md5(str(time.time()).encode()).hexdigest()[:16]
            disk_serial = "DISK-" + hashlib.md5(str(time.time() + 1).encode()).hexdigest()[:16]
            motherboard_uuid = "MB-" + hashlib.md5(str(time.time() + 2).encode()).hexdigest()[:16]
            
            # 生成综合指纹
            fingerprint_data = f"{cpu_id}|{disk_serial}|{motherboard_uuid}"
            fingerprint = hashlib.sha256(fingerprint_data.encode()).hexdigest()
            
            return {
                "success": True,
                "fingerprint": fingerprint,
                "components": {
                    "cpu_id": cpu_id,
                    "disk_serial": disk_serial,
                    "motherboard_uuid": motherboard_uuid
                }
            }
        except Exception as e:
            return {"error": str(e)}
    
    def verify_fingerprint(self, fingerprint):
        """验证硬件指纹"""
        try:
            # 获取当前硬件指纹
            current_fingerprint = self.get_fingerprint()
            if "error" in current_fingerprint:
                return current_fingerprint
            
            # 验证指纹
            if current_fingerprint["fingerprint"] == fingerprint:
                return {"success": True, "message": "硬件指纹验证通过"}
            else:
                return {"error": "硬件指纹验证失败"}
        except Exception as e:
            return {"error": str(e)}

# 测试代码
if __name__ == "__main__":
    auth_service = AuthService()
    hardware_service = HardwareFingerprint()
    
    # 测试获取硬件指纹
    fingerprint = hardware_service.get_fingerprint()
    print("硬件指纹:", fingerprint)
    
    # 测试生成令牌
    token_result = auth_service.generate_token(fingerprint["fingerprint"])
    print("生成令牌:", token_result)
    
    # 测试验证令牌
    if "token_secret" in token_result:
        validate_result = auth_service.validate_token(token_result["token_secret"])
        print("验证令牌:", validate_result)
    
    # 测试获取所有令牌
    all_tokens = auth_service.get_all_tokens()
    print("所有令牌:", all_tokens)
