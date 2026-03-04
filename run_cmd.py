# run_cmd.py
import subprocess
import json
from typing import Optional

def run_cmd_command(
    command: str, 
    timeout: int = 30, 
    allow_high_risk: bool = False
) -> str:
    """
    安全执行Windows CMD命令的MCP工具函数，供AI调用
    Args:
        command: 要执行的CMD命令字符串（示例："dir C:\\Code"、"ipconfig /all"）
        timeout: 命令执行超时时间（秒），默认30秒
        allow_high_risk: 是否允许执行高危命令（如del/format/shutdown），默认False（禁止）
    Returns:
        str: JSON格式的执行结果字符串，包含以下字段：
            - status: 执行状态（success/failed/timeout/forbidden）
            - message: 状态描述信息
            - command: 执行的原始命令
            - stdout: 命令正常输出内容
            - stderr: 命令错误输出内容
    """
    # 定义Windows高危命令黑名单，防止AI误操作
    high_risk_commands = [
        "del ", "erase ", "rmdir ", "rd ", "format ", "sys ",
        "net user ", "taskkill /f ", "shutdown ", "restart ",
        "diskpart", "mkfs ", "attrib +s +h "
    ]

    # 高危命令拦截逻辑
    if not allow_high_risk:
        for risky_cmd in high_risk_commands:
            if risky_cmd.lower() in command.lower():
                result = {
                    "status": "forbidden",
                    "message": "禁止执行高危命令！如需执行请将allow_high_risk参数设为True",
                    "command": command,
                    "stdout": "",
                    "stderr": ""
                }
                return json.dumps(result, indent=4, ensure_ascii=False)

    # 初始化返回结果字典
    result: dict[str, Optional[str]] = {
        "status": "",
        "message": "",
        "command": command,
        "stdout": "",
        "stderr": ""
    }

    try:
        # 执行CMD命令（适配Windows环境，处理中文编码）
        proc = subprocess.run(
            ["cmd", "/c", command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            encoding="utf-8",
            errors="replace"  # 处理编码异常字符
        )

        # 解析执行结果
        if proc.returncode == 0:
            result["status"] = "success"
            result["message"] = "命令执行成功"
            result["stdout"] = proc.stdout.strip()
        else:
            result["status"] = "failed"
            result["message"] = f"命令执行失败，返回码：{proc.returncode}"
            result["stdout"] = proc.stdout.strip()
            result["stderr"] = proc.stderr.strip()

    except subprocess.TimeoutExpired:
        result["status"] = "timeout"
        result["message"] = f"命令执行超时（超时时间：{timeout}秒）"
    except Exception as e:
        result["status"] = "failed"
        result["message"] = f"命令执行异常：{str(e)}"
        result["stderr"] = str(e)

    # 返回JSON格式字符串（符合MCP工具函数返回要求）
    return json.dumps(result, indent=4, ensure_ascii=False)