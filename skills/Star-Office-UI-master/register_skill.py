# D:\OpenClaw\skills\Star-Office-UI-master\register_skill.py
import os
import subprocess
import json
from pathlib import Path

# 技能根目录
SKILL_ROOT = Path(__file__).parent
# 后端启动脚本路径
BACKEND_APP = SKILL_ROOT / "backend" / "app.py"
# 状态文件路径
STATE_FILE = SKILL_ROOT / "state.json"
# 状态修改脚本
SET_STATE_SCRIPT = SKILL_ROOT / "set_state.py"

def init_skill():
    """初始化技能：复制状态模板文件为正式状态文件（首次执行）"""
    state_sample = SKILL_ROOT / "state.sample.json"
    if not STATE_FILE.exists() and state_sample.exists():
        with open(state_sample, "r", encoding="utf-8") as f:
            state_data = json.load(f)
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state_data, f, ensure_ascii=False, indent=2)
    return "技能初始化完成，状态文件已准备"

def start_backend():
    """启动Star Office UI后端服务（核心功能）"""
    if not BACKEND_APP.exists():
        return "错误：后端文件 app.py 不存在，请检查目录"
    
    # 启动后端（后台运行，避免阻塞）
    try:
        # Windows系统启动命令
        cmd = [
            "python", str(BACKEND_APP)
        ]
        # 启动进程并后台运行
        subprocess.Popen(
            cmd,
            cwd=str(SKILL_ROOT / "backend"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True
        )
        return "Star Office UI后端已启动！请访问 http://127.0.0.1:18791 查看像素办公室看板"
    except Exception as e:
        return f"启动失败：{str(e)}"

def set_agent_state(state_type, state_desc):
    """修改Agent状态（如writing/syncing/error/idle）"""
    if not SET_STATE_SCRIPT.exists():
        return "错误：set_state.py 脚本不存在"
    
    valid_states = ["writing", "syncing", "error", "idle"]
    if state_type not in valid_states:
        return f"无效状态！仅支持：{valid_states}"
    
    try:
        cmd = [
            "python", str(SET_STATE_SCRIPT),
            state_type, state_desc
        ]
        result = subprocess.run(
            cmd,
            cwd=str(SKILL_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8"
        )
        if result.returncode == 0:
            return f"状态已更新为【{state_type}】：{state_desc}"
        else:
            return f"状态修改失败：{result.stderr}"
    except Exception as e:
        return f"执行脚本出错：{str(e)}"

def public_access():
    """公网访问（Cloudflare Tunnel）"""
    try:
        # 检查是否安装了cloudflared
        check = subprocess.run(
            ["cloudflared", "--version"],
            capture_output=True,
            text=True
        )
        if check.returncode != 0:
            return "未安装cloudflared！请先安装（https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/）"
        
        # 启动Cloudflare Tunnel
        cmd = ["cloudflared", "tunnel", "--url", "http://127.0.0.1:18791"]
        subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True
        )
        return "Cloudflare Tunnel已启动，稍后会生成公网链接（请查看命令行输出）"
    except Exception as e:
        return f"公网访问启动失败：{str(e)}"

# OpenClaw 技能注册核心函数（固定格式）
def register():
    """
    注册技能到OpenClaw，返回技能元数据和功能映射
    """
    return {
        "skill_id": "star-office-ui",  # 唯一ID，和目录名一致
        "skill_name": "Star Office UI 像素办公室看板",
        "description": "一键化部署像素办公室看板，支持多Agent加入、状态可视化、移动端查看与公网访问",
        "version": "1.0.0",
        "functions": {
            "init": init_skill,          # 初始化技能
            "start": start_backend,      # 启动看板
            "set_state": set_agent_state, # 修改Agent状态
            "public_access": public_access # 公网访问
        },
        "trigger_words": [
            "启动像素办公室", "打开Star Office UI",
            "修改办公室状态", "办公室公网访问"
        ]
    }

# 测试用（可选，运行脚本可验证功能）
if __name__ == "__main__":
    print("初始化技能：", init_skill())
    print("启动后端：", start_backend())
    # 测试修改状态
    print("修改状态：", set_agent_state("writing", "正在帮你整理文档"))