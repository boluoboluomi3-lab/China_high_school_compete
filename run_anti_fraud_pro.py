from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path


ROOT = Path(__file__).resolve().parent
APP_PORT = 8449
API_PORT = 8000
OLD_APP_PORT = 8501


def run(command: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=ROOT, text=True, **kwargs)


def stop_ports() -> None:
    ps = f"""
$ports=@({APP_PORT},{API_PORT},{OLD_APP_PORT});
foreach($port in $ports){{
  $conns=Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue;
  foreach($conn in $conns){{
    if($conn.OwningProcess){{
      Write-Host "Stopping port $port process $($conn.OwningProcess)";
      Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue;
    }}
  }}
}}
"""
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def wait_url(url: str, timeout: int = 35) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def start_process(name: str, args: list[str]) -> subprocess.Popen:
    log_dir = ROOT / "data" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"{name}.log"
    fh = log_file.open("a", encoding="utf-8")
    fh.write("\n\n==== START ====\n")
    fh.flush()
    return subprocess.Popen(
        args,
        cwd=ROOT,
        stdout=fh,
        stderr=subprocess.STDOUT,
        creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
    )


def main() -> int:
    print("=" * 56)
    print("反诈先锋 Pro 启动器")
    print("=" * 56)
    print(f"项目目录: {ROOT}")
    print(f"页面地址: http://localhost:{APP_PORT}")
    print(f"本地后端: http://127.0.0.1:{API_PORT}")
    print()

    print("[1/5] 检查 Python 环境...")
    print(f"Python: {sys.executable}")

    print("[2/5] 清理旧端口...")
    stop_ports()

    print("[3/5] 初始化本机数据库...")
    check = run(
        [
            sys.executable,
            "-c",
            "from backend.local_store import get_store; print(get_store().db_path)",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(check.stdout.strip())
    if check.returncode != 0:
        print("数据库初始化失败。请把上面的错误截图发给我。")
        return 1

    print("[4/5] 启动本地后端和页面...")
    api_proc = start_process(
        "api_8000",
        [sys.executable, "-m", "uvicorn", "backend.api_server:app", "--host", "127.0.0.1", "--port", str(API_PORT)],
    )
    app_proc = start_process(
        "app_8449",
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "python/improved_app.py",
            f"--server.port={APP_PORT}",
            "--browser.gatherUsageStats=false",
        ],
    )
    print(f"后端进程 PID: {api_proc.pid}")
    print(f"页面进程 PID: {app_proc.pid}")

    print("[5/5] 等待页面启动...")
    app_ok = wait_url(f"http://localhost:{APP_PORT}/_stcore/health")
    api_ok = wait_url(f"http://127.0.0.1:{API_PORT}/health", timeout=10)

    print()
    if app_ok:
        print(f"页面启动成功: http://localhost:{APP_PORT}")
        webbrowser.open(f"http://localhost:{APP_PORT}")
    else:
        print("页面没有在预期时间内启动。请查看 data/logs/app_8449.log")

    if api_ok:
        print(f"后端启动成功: http://127.0.0.1:{API_PORT}")
    else:
        print("后端没有在预期时间内启动。请查看 data/logs/api_8000.log")

    print()
    print("这个窗口可以关掉，服务会继续运行。")
    print("如果要停止服务，双击 STOP_APP.bat。")
    return 0 if app_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
