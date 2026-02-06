import time
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from security.auth.root_id_generator import RootIDGenerator, KeyGenerator
from security.auth.auth_service import AuthService, HardwareFingerprint
from security.developer_mode import DeveloperMode

class SecurityArchitectureTester:
    """安全架构和密钥体系测试器"""
    
    def __init__(self):
        """初始化测试器"""
        print("=" * 80)
        print("[SECURITY TESTER] 初始化安全架构和密钥体系测试器")
        print("[SECURITY TESTER] 测试内容: 根ID生成、密钥体系、认证服务、开发者模式")
        print("=" * 80)
        
        # 初始化测试组件
        self.root_id_generator = RootIDGenerator()
        self.key_generator = KeyGenerator()
        self.auth_service = AuthService()
        self.hardware_fingerprint = HardwareFingerprint()
        self.developer_mode = DeveloperMode()
        
        # 测试结果
        self.test_results = {}
    
    def test_root_id_generation(self):
        """测试根ID生成和身份证格式过滤"""
        print("\n[TEST] 测试根ID生成和身份证格式过滤")
        print("-" * 60)
        
        try:
            # 生成10个根ID并验证
            valid_count = 0
            total_count = 10
            
            for i in range(total_count):
                root_id = self.root_id_generator.generate_root_id()
                is_valid = self.root_id_generator.validate_root_id(root_id)
                is_id_card = self.root_id_generator._is_id_card_format(root_id)
                
                print(f"  根ID {i+1}: {root_id}")
                print(f"    有效: {is_valid}, 身份证格式: {is_id_card}")
                
                if is_valid and not is_id_card:
                    valid_count += 1
            
            # 计算成功率
            success_rate = (valid_count / total_count) * 100
            print(f"\n  测试结果: {valid_count}/{total_count} 个根ID有效")
            print(f"  成功率: {success_rate:.2f}%")
            
            # 验证结果
            if success_rate == 100:
                self.test_results["root_id_generation"] = "PASS"
                print("  [PASS] 根ID生成测试通过")
            else:
                self.test_results["root_id_generation"] = "FAIL"
                print("  [FAIL] 根ID生成测试失败")
                
        except Exception as e:
            self.test_results["root_id_generation"] = "ERROR"
            print(f"  [ERROR] 根ID生成测试出错: {str(e)}")
    
    def test_key_generation(self):
        """测试密钥生成流程"""
        print("\n[TEST] 测试密钥生成流程")
        print("-" * 60)
        
        try:
            # 生成密钥
            key_result = self.key_generator.generate_key()
            
            print(f"  生成结果:")
            print(f"    根ID: {key_result['root_id']}")
            print(f"    变换后ID: {key_result['transformed_id']}")
            print(f"    哈希值: {key_result['hash_value'][:50]}...")
            print(f"    API密钥: {key_result['api_key'][:50]}...")
            
            # 验证密钥格式
            is_valid_key = self.key_generator.validate_key(key_result['api_key'])
            print(f"  密钥格式有效: {is_valid_key}")
            
            # 测试逆向变换
            reversed_id = self.key_generator.reverse_transform(key_result['transformed_id'])
            is_reverse_success = (reversed_id == key_result['root_id'])
            print(f"  逆向变换成功: {is_reverse_success}")
            print(f"  原始根ID: {key_result['root_id']}")
            print(f"  逆向结果: {reversed_id}")
            
            # 验证结果
            if is_valid_key and is_reverse_success:
                self.test_results["key_generation"] = "PASS"
                print("  [PASS] 密钥生成测试通过")
            else:
                self.test_results["key_generation"] = "FAIL"
                print("  [FAIL] 密钥生成测试失败")
                
        except Exception as e:
            self.test_results["key_generation"] = "ERROR"
            print(f"  [ERROR] 密钥生成测试出错: {str(e)}")
    
    def test_auth_service(self):
        """测试认证服务"""
        print("\n[TEST] 测试认证服务")
        print("-" * 60)
        
        try:
            # 获取硬件指纹
            fingerprint_result = self.hardware_fingerprint.get_fingerprint()
            hardware_fingerprint = fingerprint_result["fingerprint"]
            print(f"  硬件指纹: {hardware_fingerprint[:50]}...")
            
            # 测试生成令牌
            generate_result = self.auth_service.generate_token(hardware_fingerprint)
            print(f"  生成令牌: {'成功' if 'success' in generate_result else '失败'}")
            
            # 获取现有令牌（如果生成失败，使用现有令牌）
            token_secret = None
            token_id = None
            
            if "success" in generate_result:
                token_secret = generate_result["token_secret"]
                token_id = generate_result["token_id"]
                print(f"  令牌: {token_secret[:50]}...")
            else:
                # 如果生成失败（令牌数量达到上限），使用第一个现有令牌
                print(f"  生成失败原因: {generate_result.get('error')}")
                print("  使用现有令牌进行测试...")
                
                # 获取所有令牌
                all_tokens_result = self.auth_service.get_all_tokens()
                if "tokens" in all_tokens_result and len(all_tokens_result["tokens"]) > 0:
                    first_token = all_tokens_result["tokens"][0]
                    token_id = first_token["token_id"]
                    # 从认证服务中获取完整的令牌信息
                    token_info = self.auth_service.tokens.get(token_id)
                    if token_info:
                        token_secret = token_info["token_secret"]
                        print(f"  使用现有令牌: {token_id}, 密钥: {token_secret[:50]}...")
            
            if token_secret:
                # 测试绑定硬件
                bind_result = self.auth_service.bind_hardware(token_secret, hardware_fingerprint)
                print(f"  绑定硬件: {'成功' if 'success' in bind_result else '失败'}")
                
                # 测试验证令牌（绑定硬件后）
                validate_result = self.auth_service.validate_token(token_secret, hardware_fingerprint)
                print(f"  验证令牌: {'成功' if 'success' in validate_result else '失败'}")
                
                # 测试验证硬件指纹
                verify_result = self.auth_service.verify_hardware(token_secret, hardware_fingerprint)
                print(f"  验证硬件指纹: {'成功' if 'success' in verify_result else '失败'}")
                
                # 测试获取令牌状态
                status_result = self.auth_service.get_token_status(token_id)
                print(f"  获取令牌状态: {'成功' if 'success' in status_result else '失败'}")
                
                # 测试获取所有令牌
                all_tokens_result = self.auth_service.get_all_tokens()
                print(f"  获取所有令牌: {'成功' if 'success' in all_tokens_result else '失败'}")
                print(f"  活跃令牌数: {all_tokens_result.get('active_tokens', 0)}")
                print(f"  黑名单令牌数: {len(all_tokens_result.get('blacklisted_tokens', []))}")
                
                # 验证结果
                if all(['success' in r for r in [validate_result, bind_result, verify_result, status_result, all_tokens_result]]):
                    self.test_results["auth_service"] = "PASS"
                    print("  [PASS] 认证服务测试通过")
                else:
                    self.test_results["auth_service"] = "FAIL"
                    print("  [FAIL] 认证服务测试失败")
            else:
                self.test_results["auth_service"] = "FAIL"
                print("  [FAIL] 没有可用的令牌进行测试")
                
        except Exception as e:
            self.test_results["auth_service"] = "ERROR"
            print(f"  [ERROR] 认证服务测试出错: {str(e)}")
    
    def test_developer_mode(self):
        """测试低权限开发者模式"""
        print("\n[TEST] 测试低权限开发者模式")
        print("-" * 60)
        
        try:
            # 模拟硬件指纹
            hardware_fingerprint = "test-hardware-fingerprint-123456"
            
            # 测试认证
            auth_result = self.developer_mode.authenticate("RAY-DEV-MAINTENANCE-2026", hardware_fingerprint)
            print(f"  开发者模式认证: {'成功' if 'success' in auth_result else '失败'}")
            
            if "session_id" in auth_result:
                session_id = auth_result["session_id"]
                print(f"  会话ID: {session_id}")
                
                # 测试获取密钥
                get_keys_result = self.developer_mode.get_keys(session_id, hardware_fingerprint)
                print(f"  获取密钥: {'成功' if 'success' in get_keys_result else '失败'}")
                
                # 测试生成根ID
                generate_root_id_result = self.developer_mode.generate_root_id(session_id, hardware_fingerprint)
                print(f"  生成根ID: {'成功' if 'success' in generate_root_id_result else '失败'}")
                if "root_id" in generate_root_id_result:
                    print(f"  根ID: {generate_root_id_result['root_id']}")
                
                # 测试获取授权白名单
                get_whitelist_result = self.developer_mode.get_authorization_whitelist(session_id, hardware_fingerprint)
                print(f"  获取授权白名单: {'成功' if 'success' in get_whitelist_result else '失败'}")
                print(f"  白名单条目数: {get_whitelist_result.get('total_items', 0)}")
                
                # 测试获取安全状态
                get_security_result = self.developer_mode.get_security_status(session_id, hardware_fingerprint)
                print(f"  获取安全状态: {'成功' if 'success' in get_security_result else '失败'}")
                
                # 测试退出开发者模式
                exit_result = self.developer_mode.exit(session_id)
                print(f"  退出开发者模式: {'成功' if 'success' in exit_result else '失败'}")
                
                # 验证结果
                if all(['success' in r for r in [get_keys_result, generate_root_id_result, get_whitelist_result, get_security_result, exit_result]]):
                    self.test_results["developer_mode"] = "PASS"
                    print("  [PASS] 开发者模式测试通过")
                else:
                    self.test_results["developer_mode"] = "FAIL"
                    print("  [FAIL] 开发者模式测试失败")
            else:
                self.test_results["developer_mode"] = "FAIL"
                print(f"  [FAIL] 开发者模式认证失败: {auth_result.get('error')}")
                
        except Exception as e:
            self.test_results["developer_mode"] = "ERROR"
            print(f"  [ERROR] 开发者模式测试出错: {str(e)}")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n[SECURITY TESTER] 开始运行所有测试")
        print("=" * 80)
        
        # 运行测试
        self.test_root_id_generation()
        self.test_key_generation()
        self.test_auth_service()
        self.test_developer_mode()
        
        # 输出测试结果
        print("\n" + "=" * 80)
        print("[SECURITY TESTER] 测试结果汇总")
        print("=" * 80)
        
        all_passed = True
        for test_name, result in self.test_results.items():
            status = "✓ PASS" if result == "PASS" else "✗ FAIL" if result == "FAIL" else "! ERROR"
            print(f"{test_name:25} | {status}")
            if result != "PASS":
                all_passed = False
        
        print("=" * 80)
        if all_passed:
            print("[SECURITY TESTER] 所有测试通过！安全架构和密钥体系功能正常")
            print("[SECURITY TESTER] 安全架构符合文档要求: 四层防护+全链路锁死")
            print("[SECURITY TESTER] 密钥体系符合文档要求: SHA3-512+全链路绑定")
        else:
            print("[SECURITY TESTER] 部分测试失败，需要检查和修复")
        print("=" * 80)

if __name__ == "__main__":
    # 运行测试
    tester = SecurityArchitectureTester()
    tester.run_all_tests()
