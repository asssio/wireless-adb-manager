"""无线 ADB/scrcpy 核心逻辑。此项目不依赖原来的基础版脚本。"""

from __future__ import annotations

import json
import re
import socket
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


LogCallback = Callable[[str], None]


class AdbError(RuntimeError):
    pass


class UsbRequiredError(AdbError):
    pass


@dataclass(frozen=True)
class ConnectionInfo:
    endpoint: str
    ip: str
    port: int
    reused: bool


class WirelessAdb:
    def __init__(self, app_dir: Path, log: LogCallback, port: int = 5555) -> None:
        self.app_dir = app_dir
        self.log = log
        self.port = port
        self.adb = self._require_file("adb.exe")
        self.scrcpy = self._require_file("scrcpy.exe")
        self.state_file = app_dir / ".wireless_adb_state.json"

    def _require_file(self, name: str) -> Path:
        path = self.app_dir / name
        if not path.is_file():
            raise AdbError(f"找不到 {name}，请将 {name} 及其依赖文件放到项目目录：{self.app_dir}")
        return path

    def _run(self, arguments: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
        result = subprocess.run(
            arguments,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if check and result.returncode != 0:
            raise AdbError(result.stdout.strip() or f"命令执行失败，错误码 {result.returncode}")
        return result

    def start_server(self) -> None:
        self.log("启动 ADB 服务……")
        self._run([str(self.adb), "start-server"])

    def load_endpoint(self) -> str | None:
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            endpoint = data.get("wireless_serial")
            return endpoint if isinstance(endpoint, str) else None
        except (OSError, ValueError, TypeError):
            return None

    def save_endpoint(self, endpoint: str) -> None:
        self.state_file.write_text(
            json.dumps({"wireless_serial": endpoint}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def try_endpoint(self, endpoint: str) -> bool:
        self.log(f"尝试连接 {endpoint}……")
        connected = self._run([str(self.adb), "connect", endpoint], check=False)
        if connected.returncode != 0 or re.search(
            r"failed|cannot|refused|timed out|no route", connected.stdout, re.IGNORECASE
        ):
            return False
        state = self._run([str(self.adb), "-s", endpoint, "get-state"], check=False)
        return state.returncode == 0 and state.stdout.strip() == "device"

    def get_usb_device(self) -> str:
        output = self._run([str(self.adb), "devices"]).stdout
        devices: list[str] = []
        unauthorized = False
        for line in output.splitlines()[1:]:
            columns = line.split()
            if len(columns) < 2:
                continue
            serial, state = columns[0], columns[1]
            is_usb = ":" not in serial and not serial.startswith("emulator-")
            if is_usb and state == "device":
                devices.append(serial)
            elif is_usb and state == "unauthorized":
                unauthorized = True
        if not devices:
            if unauthorized:
                raise UsbRequiredError("手机未授权。请解锁手机并确认“允许 USB 调试”。")
            raise UsbRequiredError("未检测到 USB ADB 设备。请插入 USB 数据线并开启 USB 调试。")
        if len(devices) > 1:
            raise AdbError(f"检测到多台 USB 设备：{', '.join(devices)}。请只保留一台。")
        return devices[0]

    def get_wifi_ip(self, serial: str) -> str:
        output = self._run(
            [str(self.adb), "-s", serial, "shell", "ip", "-f", "inet", "addr", "show", "wlan0"],
            check=False,
        ).stdout
        match = re.search(r"\binet\s+(\d{1,3}(?:\.\d{1,3}){3})/", output)
        if not match:
            output = self._run([str(self.adb), "-s", serial, "shell", "ip", "route"], check=False).stdout
            match = re.search(r"\bsrc\s+(\d{1,3}(?:\.\d{1,3}){3})", output)
        if not match:
            raise AdbError("无法获取手机 WLAN IP，请确认手机 Wi-Fi 已开启。")
        return match.group(1)

    @staticmethod
    def wait_for_port(ip: str, port: int, timeout: int = 20) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                with socket.create_connection((ip, port), timeout=1):
                    return True
            except OSError:
                time.sleep(1)
        return False

    def connect(self) -> ConnectionInfo:
        self.start_server()
        previous = self.load_endpoint()
        if previous and self.try_endpoint(previous):
            ip, port_text = previous.rsplit(":", 1)
            self.log("上次的无线 ADB 仍然有效，无需 USB。")
            return ConnectionInfo(previous, ip, int(port_text), True)

        self.log("上次连接无效，检查 USB 设备……")
        serial = self.get_usb_device()
        self.log(f"USB 设备：{serial}")
        ip = self.get_wifi_ip(serial)
        self.log(f"WLAN IP：{ip}")
        output = self._run([str(self.adb), "-s", serial, "tcpip", str(self.port)]).stdout.strip()
        self.log(output or f"adbd 已切换到 TCP {self.port}")
        self.log("等待手机端 adbd 开放端口……")
        if not self.wait_for_port(ip, self.port):
            raise AdbError(
                f"20 秒内无法访问 {ip}:{self.port}。请检查手机/电脑是否在同一局域网，以及路由器 AP 隔离。"
            )
        endpoint = f"{ip}:{self.port}"
        if not self.try_endpoint(endpoint):
            raise AdbError(f"无法连接无线 ADB：{endpoint}")
        self.save_endpoint(endpoint)
        self.log("无线 ADB 已连接，现在可以拔掉 USB 线。")
        return ConnectionInfo(endpoint, ip, self.port, False)

    def start_scrcpy(self, endpoint: str, arguments: list[str]) -> None:
        command = [str(self.scrcpy), "-s", endpoint, *arguments]
        self.log("启动 scrcpy：" + subprocess.list2cmdline(command))
        subprocess.Popen(command, cwd=self.app_dir)

    def disconnect(self, endpoint: str) -> None:
        self._run([str(self.adb), "disconnect", endpoint], check=False)
        self.log(f"已断开无线 ADB：{endpoint}")

