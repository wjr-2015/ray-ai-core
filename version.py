#!/usr/bin/env python3

# Ray AI 联合体版本信息
# 版本: 3.0.0
# 日期: 2026-02-02

# 版本号
VERSION = "3.0.0"

# 版本名称
VERSION_NAME = "Ray AI 联合体 3.0"

# 版本描述
VERSION_DESCRIPTION = "跨平台支持，API能力扩展，系统级安全防护"

# 发布日期
RELEASE_DATE = "2026-02-02"

# 支持的平台
SUPPORTED_PLATFORMS = [
    "Windows",
    "Linux",
    "macOS"
]

# 核心功能
CORE_FEATURES = [
    "跨平台适配",
    "API能力扩展",
    "系统级安全防护",
    "多模型协同",
    "私有化部署"
]

# API 版本
API_VERSION = "v1"

# 服务端口
SERVICE_PORTS = {
    "api": 5000,
    "monitor": 8080,
    "admin": 9090
}

# 授权令牌数量
AUTH_TOKEN_COUNT = 8

# 安全级别
SECURITY_LEVEL = "military-grade"

# 项目专属联络邮箱
PROJECT_EMAIL = "Ray Development Team@Ray-AI.com"

# 系统要求
SYSTEM_REQUIREMENTS = {
    "python": "3.8+",
    "windows": "7+",
    "linux": "Ubuntu 18.04+ / CentOS 7+",
    "macos": "10.14+"
}

# 版本历史
VERSION_HISTORY = [
    {
        "version": "3.0.0",
        "date": "2026-02-02",
        "description": "跨平台支持，API能力扩展，系统级安全防护"
    },
    {
        "version": "2.5.0",
        "date": "2025-12-01",
        "description": "完整多AI组合体，系统级反制，双进程守护"
    },
    {
        "version": "2.0.0",
        "date": "2025-06-01",
        "description": "重构安全体系，新增令牌绑定，客户端自毁"
    },
    {
        "version": "0.0.1",
        "date": "2024-01-01",
        "description": "基础单一LLM大语言模型，初步安全防护"
    }
]

# 版本信息字典
VERSION_INFO = {
    "version": VERSION,
    "version_name": VERSION_NAME,
    "description": VERSION_DESCRIPTION,
    "release_date": RELEASE_DATE,
    "supported_platforms": SUPPORTED_PLATFORMS,
    "core_features": CORE_FEATURES,
    "api_version": API_VERSION,
    "service_ports": SERVICE_PORTS,
    "auth_token_count": AUTH_TOKEN_COUNT,
    "security_level": SECURITY_LEVEL,
    "project_email": PROJECT_EMAIL,
    "system_requirements": SYSTEM_REQUIREMENTS,
    "version_history": VERSION_HISTORY
}

# 测试代码
if __name__ == "__main__":
    import json
    print("Ray AI 联合体版本信息")
    print("=" * 50)
    print(f"版本: {VERSION}")
    print(f"名称: {VERSION_NAME}")
    print(f"描述: {VERSION_DESCRIPTION}")
    print(f"发布日期: {RELEASE_DATE}")
    print(f"支持平台: {', '.join(SUPPORTED_PLATFORMS)}")
    print(f"安全级别: {SECURITY_LEVEL}")
    print(f"项目邮箱: {PROJECT_EMAIL}")
    print(f"API版本: {API_VERSION}")
    print(f"服务端口: {SERVICE_PORTS}")
    print("=" * 50)
    print("版本历史:")
    for item in VERSION_HISTORY:
        print(f"- {item['version']} ({item['date']}): {item['description']}")
    print("=" * 50)
    print("完整版本信息:")
    print(json.dumps(VERSION_INFO, indent=2, ensure_ascii=False))
