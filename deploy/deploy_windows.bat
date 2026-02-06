@echo off

REM Ray AI 联合体 Windows 部署脚本
REM 版本: 3.0.0
REM 日期: 2026-02-02

setlocal enabledelayedexpansion

echo ===============================================
echo        Ray AI 联合体 Windows 部署脚本

echo ===============================================
echo 版本: 3.0.0
echo 平台: Windows
echo 日期: 2026-02-02
echo ===============================================

REM 检查管理员权限
echo 检查管理员权限...
net session >nul 2>&1
if %errorLevel% neq 0 (
echo 错误: 需要管理员权限运行此脚本
echo 请右键点击脚本并选择"以管理员身份运行"
pause
exit /b 1
)

echo 管理员权限检查通过

REM 检查 Python 环境
echo 检查 Python 环境...
python --version >nul 2>&1
if %errorLevel% neq 0 (
echo 错误: 未检测到 Python 环境
echo 请安装 Python 3.8 或更高版本
pause
exit /b 1
)

for /f "tokens=2 delims= " %%i in ('python --version') do set PYTHON_VERSION=%%i
echo 检测到 Python 版本: !PYTHON_VERSION!

REM 检查依赖包
echo 检查依赖包...
pip list | findstr "Flask" >nul 2>&1
if %errorLevel% neq 0 (
echo 安装依赖包...
pip install Flask
)

echo 依赖包检查完成

REM 创建服务
echo 创建 Ray AI 服务...
set SERVICE_NAME=RayAIService
set SERVICE_DISPLAY_NAME="Ray AI 联合体服务"
set SCRIPT_PATH=%~dp0..\core\api\api_server.py

REM 检查脚本是否存在
if not exist "%SCRIPT_PATH%" (
echo 错误: 找不到 API 服务器脚本
echo 脚本路径: %SCRIPT_PATH%
pause
exit /b 1
)

echo 脚本路径: %SCRIPT_PATH%

REM 创建服务
echo 创建 Windows 服务...
sc create "%SERVICE_NAME%" binPath= "python %SCRIPT_PATH%" DisplayName= %SERVICE_DISPLAY_NAME% start= auto
if %errorLevel% neq 0 (
echo 错误: 创建服务失败
echo 请检查服务是否已存在或权限是否足够
pause
exit /b 1
)

echo 服务创建成功

REM 启动服务
echo 启动 Ray AI 服务...
sc start "%SERVICE_NAME%"
if %errorLevel% neq 0 (
echo 错误: 启动服务失败
echo 请检查服务状态或系统日志
pause
exit /b 1
)

echo 服务启动成功

REM 检查服务状态
echo 检查服务状态...
timeout /t 5 /nobreak >nul
sc query "%SERVICE_NAME%" | findstr "STATE"

REM 配置防火墙
echo 配置 Windows 防火墙...
for %%p in (5000 8080 9090) do (
    netsh advfirewall firewall add rule name="Ray AI Port %%p" dir=in action=allow protocol=TCP localport=%%p
)

echo 防火墙配置完成

REM 安全初始化
echo 执行安全初始化...
python "%~dp0..\security\cross_platform_security.py"

echo 安全初始化完成

REM 显示部署结果
echo ===============================================
echo        Ray AI 联合体部署完成
echo ===============================================
echo 服务名称: %SERVICE_NAME%
echo 显示名称: %SERVICE_DISPLAY_NAME%
echo 启动类型: 自动
echo 运行状态: 已启动
echo ===============================================
echo 访问地址:
echo API 服务: http://localhost:5000/api/v1
echo 监控页面: http://localhost:8080
echo 管理页面: http://localhost:9090
echo ===============================================
echo 部署完成！
echo 请使用授权令牌进行激活
echo ===============================================

pause
exit /b 0