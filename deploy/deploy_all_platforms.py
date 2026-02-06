#!/usr/bin/env python3

# Ray AI 联合体跨平台部署脚本
# 版本: 3.0.0
# 日期: 2026-02-02

import os
import sys
import platform
import subprocess
import json

class CrossPlatformDeployer:
    def __init__(self):
        """初始化跨平台部署器"""
        self.platform = platform.system().lower()
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(self.script_dir)
        
        print("===============================================")
        print("        Ray AI 联合体跨平台部署脚本")
        print("===============================================")
        print(f"版本: 3.0.0")
        print(f"检测到平台: {self.platform}")
        print(f"脚本目录: {self.script_dir}")
        print(f"项目根目录: {self.project_root}")
        print("===============================================")
    
    def detect_platform(self):
        """检测当前平台"""
        print(f"检测到操作系统: {platform.system()} {platform.release()}")
        print(f"平台类型: {self.platform}")
        
        if self.platform == "windows":
            return "windows"
        elif self.platform == "linux":
            return "linux"
        elif self.platform == "darwin":
            return "macos"
        else:
            return "unknown"
    
    def check_requirements(self):
        """检查系统要求"""
        print("检查系统要求...")
        
        # 检查 Python 版本
        python_version = platform.python_version()
        print(f"Python 版本: {python_version}")
        
        if sys.version_info < (3, 8):
            print("错误: 需要 Python 3.8 或更高版本")
            return False
        
        # 检查依赖包
        print("检查依赖包...")
        try:
            import Flask
            print("Flask 已安装")
        except ImportError:
            print("Flask 未安装，将在部署时自动安装")
        
        # 检查 API 服务器脚本
        api_server_path = os.path.join(self.project_root, "core", "api", "api_server.py")
        if not os.path.exists(api_server_path):
            print(f"错误: 找不到 API 服务器脚本: {api_server_path}")
            return False
        
        print("系统要求检查通过")
        return True
    
    def deploy_windows(self):
        """部署到 Windows"""
        print("开始部署到 Windows 平台...")
        
        # 调用 Windows 部署脚本
        deploy_script = os.path.join(self.script_dir, "deploy_windows.bat")
        if not os.path.exists(deploy_script):
            print(f"错误: 找不到 Windows 部署脚本: {deploy_script}")
            return False
        
        print(f"执行部署脚本: {deploy_script}")
        try:
            # 使用管理员权限运行
            result = subprocess.run(
                ["cmd.exe", "/c", deploy_script],
                check=True,
                capture_output=True,
                text=True
            )
            print("部署脚本执行结果:")
            print(result.stdout)
            if result.stderr:
                print("错误输出:")
                print(result.stderr)
            return True
        except subprocess.CalledProcessError as e:
            print(f"部署失败: {e}")
            print(f"错误输出: {e.stderr}")
            return False
    
    def deploy_linux(self):
        """部署到 Linux"""
        print("开始部署到 Linux 平台...")
        
        # 调用 Linux 部署脚本
        deploy_script = os.path.join(self.script_dir, "deploy_linux.sh")
        if not os.path.exists(deploy_script):
            print(f"错误: 找不到 Linux 部署脚本: {deploy_script}")
            return False
        
        # 设置执行权限
        os.chmod(deploy_script, 0o755)
        
        print(f"执行部署脚本: {deploy_script}")
        try:
            # 使用 sudo 运行
            result = subprocess.run(
                ["sudo", deploy_script],
                check=True,
                capture_output=True,
                text=True
            )
            print("部署脚本执行结果:")
            print(result.stdout)
            if result.stderr:
                print("错误输出:")
                print(result.stderr)
            return True
        except subprocess.CalledProcessError as e:
            print(f"部署失败: {e}")
            print(f"错误输出: {e.stderr}")
            return False
    
    def deploy_macos(self):
        """部署到 macOS"""
        print("开始部署到 macOS 平台...")
        
        # 调用 macOS 部署脚本
        deploy_script = os.path.join(self.script_dir, "deploy_macos.sh")
        if not os.path.exists(deploy_script):
            print(f"错误: 找不到 macOS 部署脚本: {deploy_script}")
            return False
        
        # 设置执行权限
        os.chmod(deploy_script, 0o755)
        
        print(f"执行部署脚本: {deploy_script}")
        try:
            # 使用 sudo 运行
            result = subprocess.run(
                ["sudo", deploy_script],
                check=True,
                capture_output=True,
                text=True
            )
            print("部署脚本执行结果:")
            print(result.stdout)
            if result.stderr:
                print("错误输出:")
                print(result.stderr)
            return True
        except subprocess.CalledProcessError as e:
            print(f"部署失败: {e}")
            print(f"错误输出: {e.stderr}")
            return False
    
    def deploy(self):
        """执行部署"""
        print("开始部署 Ray AI 联合体...")
        
        # 检测平台
        platform_type = self.detect_platform()
        
        if platform_type == "unknown":
            print("错误: 不支持的平台")
            print(f"当前平台: {self.platform}")
            print("支持的平台: Windows, Linux, macOS")
            return False
        
        # 检查系统要求
        if not self.check_requirements():
            print("系统要求检查失败")
            return False
        
        # 执行部署
        deploy_functions = {
            "windows": self.deploy_windows,
            "linux": self.deploy_linux,
            "macos": self.deploy_macos
        }
        
        deploy_function = deploy_functions.get(platform_type)
        if not deploy_function:
            print(f"错误: 找不到 {platform_type} 平台的部署函数")
            return False
        
        result = deploy_function()
        
        if result:
            print("===============================================")
            print("        部署完成！")
            print("===============================================")
            print("Ray AI 联合体服务已成功部署到您的系统")
            print("服务已自动启动并设置为开机自启")
            print("===============================================")
            print("访问地址:")
            print("API 服务: http://localhost:5000/api/v1")
            print("监控页面: http://localhost:8080")
            print("管理页面: http://localhost:9090")
            print("===============================================")
            print("请使用授权令牌进行激活")
            print("===============================================")
        else:
            print("===============================================")
            print("        部署失败！")
            print("===============================================")
            print("请检查错误信息并重新尝试")
            print("===============================================")
        
        return result
    
    def generate_deployment_report(self):
        """生成部署报告"""
        print("生成部署报告...")
        
        report = {
            "version": "3.0.0",
            "platform": self.platform,
            "os_version": platform.platform(),
            "python_version": platform.python_version(),
            "project_root": self.project_root,
            "deployment_time": self._get_timestamp(),
            "services": {
                "windows": "RayAIService",
                "linux": "ray-ai-service",
                "macos": "com.ray-ai.service"
            },
            "ports": [5000, 8080, 9090],
            "status": "completed"
        }
        
        report_path = os.path.join(self.project_root, "deployment_report.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"部署报告生成成功: {report_path}")
        return report
    
    def _get_timestamp(self):
        """获取时间戳"""
        import time
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

# 主函数
def main():
    deployer = CrossPlatformDeployer()
    success = deployer.deploy()
    
    if success:
        deployer.generate_deployment_report()
        print("部署流程完成")
        sys.exit(0)
    else:
        print("部署流程失败")
        sys.exit(1)

if __name__ == "__main__":
    main()
