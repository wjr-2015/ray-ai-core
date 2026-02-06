#!/bin/bash

# Ray AI 联合体 Linux 部署脚本
# 版本: 3.0.0
# 日期: 2026-02-02

set -e

echo "==============================================="
echo "        Ray AI 联合体 Linux 部署脚本"
echo "==============================================="
echo "版本: 3.0.0"
echo "平台: Linux"
echo "日期: 2026-02-02"
echo "==============================================="

# 检查 root 权限
if [ "$(id -u)" != "0" ]; then
    echo "错误: 需要 root 权限运行此脚本"
    echo "请使用 sudo 运行"
    exit 1
fi

echo "Root 权限检查通过"

# 检查 Python 环境
echo "检查 Python 环境..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未检测到 Python 3 环境"
    echo "请安装 Python 3.8 或更高版本"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2)
echo "检测到 Python 版本: $PYTHON_VERSION"

# 检查依赖包
echo "检查依赖包..."
if ! python3 -m pip list | grep -q Flask; then
    echo "安装依赖包..."
    python3 -m pip install Flask
fi

echo "依赖包检查完成"

# 创建服务
SERVICE_NAME="ray-ai-service"
SERVICE_DISPLAY_NAME="Ray AI 联合体服务"
SCRIPT_PATH="$(dirname "$(realpath "$0")")/../core/api/api_server.py"

# 检查脚本是否存在
if [ ! -f "$SCRIPT_PATH" ]; then
    echo "错误: 找不到 API 服务器脚本"
    echo "脚本路径: $SCRIPT_PATH"
    exit 1
fi

echo "脚本路径: $SCRIPT_PATH"

# 创建 systemd 服务文件
SERVICE_FILE="/etc/systemd/system/$SERVICE_NAME.service"
echo "创建 systemd 服务文件..."
cat > "$SERVICE_FILE" << EOF
[Unit]
Description=$SERVICE_DISPLAY_NAME
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 $SCRIPT_PATH
Restart=always
RestartSec=1
User=root

[Install]
WantedBy=multi-user.target
EOF

echo "服务文件创建成功"

# 设置权限
chmod 644 "$SERVICE_FILE"

# 重新加载 systemd 配置
echo "重新加载 systemd 配置..."
systemctl daemon-reload

# 启用服务
echo "启用 Ray AI 服务..."
systemctl enable "$SERVICE_NAME"

# 启动服务
echo "启动 Ray AI 服务..."
systemctl start "$SERVICE_NAME"

# 检查服务状态
echo "检查服务状态..."
sleep 5
systemctl status "$SERVICE_NAME"

# 配置防火墙
echo "配置 Linux 防火墙..."

# 检查防火墙类型
if command -v ufw &> /dev/null; then
    # 使用 ufw
    ufw enable
    for port in 5000 8080 9090; do
        ufw allow $port/tcp
    done
elif command -v firewall-cmd &> /dev/null; then
    # 使用 firewalld
    systemctl start firewalld
    systemctl enable firewalld
    for port in 5000 8080 9090; do
        firewall-cmd --permanent --add-port=$port/tcp
    done
    firewall-cmd --reload
else
    echo "警告: 未检测到支持的防火墙，跳过配置"
fi

echo "防火墙配置完成"

# 安全初始化
echo "执行安全初始化..."
python3 "$(dirname "$(realpath "$0")")/../security/cross_platform_security.py"

echo "安全初始化完成"

# 显示部署结果
echo "==============================================="
echo "        Ray AI 联合体部署完成"
echo "==============================================="
echo "服务名称: $SERVICE_NAME"
echo "服务文件: $SERVICE_FILE"
echo "启动类型: 自动"
echo "运行状态: 已启动"
echo "==============================================="
echo "访问地址:"
echo "API 服务: http://localhost:5000/api/v1"
echo "监控页面: http://localhost:8080"
echo "管理页面: http://localhost:9090"
echo "==============================================="
echo "部署完成！"
echo "请使用授权令牌进行激活"
echo "==============================================="

exit 0