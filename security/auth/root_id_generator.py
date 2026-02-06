import random
import hashlib
import time

class RootIDGenerator:
    """根ID生成器，生成18位真随机数并过滤身份证格式"""
    
    def __init__(self):
        """初始化根ID生成器"""
        # 初始化随机数生成器，使用系统高熵源
        self.rng = random.SystemRandom()
        
    def generate_root_id(self):
        """生成18位真随机数，过滤身份证格式"""
        attempts = 0
        max_attempts = 1000
        
        while attempts < max_attempts:
            # 生成18位随机数字
            root_id = ''.join([str(self.rng.randint(0, 9)) for _ in range(18)])
            attempts += 1
            
            # 检查是否符合身份证格式
            if not self._is_id_card_format(root_id):
                return root_id
        
        # 如果多次尝试后仍未生成，使用时间戳和随机数组合
        timestamp = str(int(time.time() * 1000000))
        random_part = ''.join([str(self.rng.randint(0, 9)) for _ in range(18 - len(timestamp))])
        root_id = timestamp + random_part
        return root_id[:18]
    
    def _is_id_card_format(self, number):
        """检查是否符合身份证格式"""
        if len(number) != 18:
            return False
        
        # 检查地区码（前6位）
        area_code = number[:6]
        if not self._is_valid_area_code(area_code):
            return False
        
        # 检查出生日期（7-14位）
        birth_date = number[6:14]
        if not self._is_valid_birth_date(birth_date):
            return False
        
        # 检查校验码（第18位）
        check_code = number[17]
        calculated_check_code = self._calculate_check_code(number[:17])
        if check_code != calculated_check_code:
            return False
        
        return True
    
    def _is_valid_area_code(self, area_code):
        """检查地区码是否有效"""
        # 简化的地区码检查，实际项目中可使用完整的地区码列表
        # 这里只检查是否为有效的6位数字
        try:
            area_code_int = int(area_code)
            # 地区码范围大致在110000-830000之间
            return 110000 <= area_code_int <= 830000
        except ValueError:
            return False
    
    def _is_valid_birth_date(self, birth_date):
        """检查出生日期是否有效"""
        try:
            year = int(birth_date[:4])
            month = int(birth_date[4:6])
            day = int(birth_date[6:8])
            
            # 检查年份范围（1900-2100）
            if year < 1900 or year > 2100:
                return False
            
            # 检查月份范围
            if month < 1 or month > 12:
                return False
            
            # 检查天数范围
            days_in_month = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
            
            # 检查闰年
            if month == 2:
                if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                    days_in_month[2] = 29
            
            if day < 1 or day > days_in_month[month]:
                return False
            
            return True
        except ValueError:
            return False
    
    def _calculate_check_code(self, id17):
        """计算身份证校验码"""
        # 加权因子
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        
        # 校验码对应表
        check_codes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
        
        # 计算加权和
        total = sum(int(id17[i]) * weights[i] for i in range(17))
        
        # 计算校验码
        check_code_index = total % 11
        return check_codes[check_code_index]
    
    def validate_root_id(self, root_id):
        """验证根ID是否符合要求"""
        # 检查长度
        if len(root_id) != 18:
            return False
        
        # 检查是否全为数字
        if not root_id.isdigit():
            return False
        
        # 检查是否符合身份证格式
        if self._is_id_card_format(root_id):
            return False
        
        return True

class KeyGenerator:
    """密钥生成器，实现完整的密钥生成流程"""
    
    def __init__(self):
        """初始化密钥生成器"""
        self.root_id_generator = RootIDGenerator()
    
    def generate_key(self):
        """生成完整的API密钥
        流程：根ID生成 → 私有可逆变换 → SHA3-512加密 → 拼接ray-前缀"""
        # 1. 生成根ID
        root_id = self.root_id_generator.generate_root_id()
        print(f"[KEY GENERATOR] 生成根ID: {root_id}")
        
        # 2. 私有可逆变换（示例实现，实际项目中使用更复杂的算法）
        transformed_id = self._private_transform(root_id)
        print(f"[KEY GENERATOR] 私有变换后: {transformed_id}")
        
        # 3. SHA3-512加密
        hash_value = hashlib.sha3_512(transformed_id.encode()).hexdigest()
        print(f"[KEY GENERATOR] SHA3-512加密后: {hash_value[:20]}...")
        
        # 4. 拼接ray-前缀
        api_key = f"ray-{hash_value}"
        print(f"[KEY GENERATOR] 生成API密钥: {api_key[:30]}...")
        
        return {
            "api_key": api_key,
            "root_id": root_id,
            "transformed_id": transformed_id,
            "hash_value": hash_value
        }
    
    def _private_transform(self, root_id):
        """私有可逆变换算法（示例实现）"""
        # 简单的示例变换：将数字按特定规则重新排列并添加偏移
        # 实际项目中应使用更复杂的可逆变换算法
        
        # 步骤1：将18位数字分成3组，每组6位
        groups = [root_id[i*6:(i+1)*6] for i in range(3)]
        
        # 步骤2：对每组数字进行处理
        processed_groups = []
        for i, group in enumerate(groups):
            # 对每组数字进行偏移处理
            offset = (i + 1) * 3
            processed_group = ''.join([str((int(digit) + offset) % 10) for digit in group])
            processed_groups.append(processed_group)
        
        # 步骤3：重新排列组的顺序
        # 第0组 → 第2组 → 第1组
        reordered_groups = [processed_groups[0], processed_groups[2], processed_groups[1]]
        
        # 步骤4：拼接处理后的组
        transformed_id = ''.join(reordered_groups)
        
        return transformed_id
    
    def reverse_transform(self, transformed_id):
        """逆向私有变换，用于内部运维溯源"""
        # 步骤1：将18位数字分成3组，每组6位
        groups = [transformed_id[i*6:(i+1)*6] for i in range(3)]
        
        # 步骤2：恢复组的顺序
        # 第0组 → 第2组 → 第1组 → 恢复为 → 第0组 → 第2组 → 第1组
        reordered_groups = [groups[0], groups[2], groups[1]]
        
        # 步骤3：对每组数字进行逆向偏移处理
        original_groups = []
        for i, group in enumerate(reordered_groups):
            offset = (i + 1) * 3
            original_group = ''.join([str((int(digit) - offset) % 10) for digit in group])
            original_groups.append(original_group)
        
        # 步骤4：拼接原始组
        original_id = ''.join(original_groups)
        
        return original_id
    
    def validate_key(self, api_key):
        """验证API密钥格式"""
        # 检查前缀
        if not api_key.startswith("ray-"):
            return False
        
        # 检查哈希部分长度
        hash_part = api_key[4:]
        if len(hash_part) != 128:
            return False
        
        # 检查哈希部分是否为有效的十六进制字符
        try:
            int(hash_part, 16)
            return True
        except ValueError:
            return False

# 测试代码
if __name__ == "__main__":
    print("测试根ID生成器")
    print("=" * 50)
    
    root_id_generator = RootIDGenerator()
    
    # 生成10个根ID并验证
    for i in range(10):
        root_id = root_id_generator.generate_root_id()
        is_valid = root_id_generator.validate_root_id(root_id)
        is_id_card = root_id_generator._is_id_card_format(root_id)
        print(f"根ID {i+1}: {root_id} | 有效: {is_valid} | 身份证格式: {is_id_card}")
    
    print("\n测试密钥生成器")
    print("=" * 50)
    
    key_generator = KeyGenerator()
    
    # 生成密钥
    key_result = key_generator.generate_key()
    print(f"API密钥: {key_result['api_key']}")
    print(f"根ID: {key_result['root_id']}")
    print(f"变换后ID: {key_result['transformed_id']}")
    print(f"哈希值: {key_result['hash_value']}")
    
    # 验证密钥格式
    is_valid_key = key_generator.validate_key(key_result['api_key'])
    print(f"密钥格式有效: {is_valid_key}")
    
    # 测试逆向变换
    reversed_id = key_generator.reverse_transform(key_result['transformed_id'])
    print(f"逆向变换结果: {reversed_id}")
    print(f"是否与原根ID一致: {reversed_id == key_result['root_id']}")
