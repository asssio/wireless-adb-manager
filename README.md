# 无线 ADB + scrcpy GUI

## 目录准备

将 scrcpy Windows 发布包中的全部文件复制到本项目根目录，至少应形成：

```text
wireless-adb-scrcpy-gui/
├── main.py
├── adb_core.py
├── adb.exe
├── scrcpy.exe
├── AdbWinApi.dll
├── AdbWinUsbApi.dll
└── 其他 scrcpy DLL
```

不要只复制 `scrcpy.exe`，它运行时还需要发布包内的 DLL。

## 安装与启动

```powershell
python -m pip install -r requirements.txt
python main.py
```

也可以双击 `启动GUI.bat`。

## 工作逻辑

1. 优先读取 `.wireless_adb_state.json`，尝试复用上次无线地址；
2. 无线地址失效时检测 USB ADB；
3. 未插 USB 或未授权时弹窗提示；
5. 等待端口开放，连接无线 ADB；
6. 使用明确的无线序列号启动 scrcpy。





