# Windows 文件监控系统日志格式说明文档

本文档详细解释了监控系统生成的日志字段含义、获取原理以及相关的代码实现位置。

## 1. 日志字段详解

### 基础信息
*   **[MODIFY] / [CREATE] / [DELETE] / [MOVE]**: **操作类型**
    *   **含义**: 标识文件发生的具体变化类型。
        *   `CREATE`: 新建文件
        *   `MODIFY`: 修改文件内容或属性
        *   `DELETE`: 删除文件
        *   `MOVE`: 移动或重命名文件
    *   **原理**: 基于 `watchdog` 库监听 Windows 文件系统事件 (ReadDirectoryChangesW API)。
    *   **代码位置**: `core/monitor.py` -> `MonitorHandler` 类中的 `on_created`, `on_modified` 等方法。

*   **[FILE]**: **文件路径**
    *   **含义**: 受影响文件的完整绝对路径。
    *   **原理**: `watchdog` 事件对象提供的 `src_path`，经过 `os.path.abspath` 处理，并添加 `\\?\` 前缀以支持超过 260 字符的长路径。
    *   **代码位置**: `core/monitor.py` -> `_enrich_event` 方法。

*   **[DEST]**: **目标路径** (仅限移动/重命名)
    *   **含义**: 文件移动或重命名后的新路径。
    *   **原理**: `watchdog` 事件对象提供的 `dest_path`。
    *   **代码位置**: `core/monitor.py` -> `_enrich_event` 方法。

*   **[SIZE]**: **文件大小**
    *   **含义**: 文件操作发生时的文件大小（KB 或 MB）。
    *   **原理**: 使用 `os.path.getsize()` 获取。注意：对于删除操作，无法获取大小。
    *   **代码位置**: `core/monitor.py` -> `_enrich_event` 方法。

### 上下文信息 (Context)
*   **[USER]**: **操作用户**
    *   **含义**: 执行该文件操作的操作系统当前登录用户。
    *   **原理**: 使用 `win32api.GetUserName()` 获取当前线程的用户标识。
    *   **代码位置**: `core/monitor.py` -> `_enrich_event` 方法。

*   **[PROC]**: **进程名称**
    *   **含义**: 触发文件操作的应用程序名称（例如 `notepad.exe`, `explorer.exe`）。
    *   **原理**:
        1.  使用 `win32gui.GetForegroundWindow()` 获取当前前台窗口句柄。
        2.  使用 `win32process.GetWindowThreadProcessId()` 获取进程 ID (PID)。
        3.  使用 `psutil.Process(pid).name()` 获取进程名称。
        *注意*: 这是一个近似值，因为 Windows 文件系统事件不直接包含 PID，我们假设前台窗口进程是操作者。
    *   **代码位置**: `core/trackers.py` -> `WindowSpy` 类。

*   **[PATH]**: **进程路径**
    *   **含义**: 应用程序的可执行文件完整路径。
    *   **原理**: `psutil.Process(pid).exe()`。
    *   **代码位置**: `core/trackers.py` -> `WindowSpy` 类。

*   **[CMD]**: **命令行参数**
    *   **含义**: 启动该进程时的完整命令行参数。
    *   **原理**: `psutil.Process(pid).cmdline()`。
    *   **代码位置**: `core/trackers.py` -> `WindowSpy` 类。

*   **[WIN]**: **窗口标题**
    *   **含义**: 当前活动窗口的标题栏文字（例如 "新建文本文档.txt - 记事本"）。
    *   **原理**: `win32gui.GetWindowText(hwnd)`。
    *   **代码位置**: `core/trackers.py` -> `WindowSpy` 类。

## 2. 技术实现概览

| 功能模块 | 关键技术/库 | 对应文件 |
| :--- | :--- | :--- |
| **文件监听** | `watchdog` (封装 Windows API) | `core/monitor.py` |
| **进程信息** | `psutil`, `pywin32` (`win32process`) | `core/trackers.py` |
| **窗口信息** | `pywin32` (`win32gui`) | `core/trackers.py` |
| **用户信息** | `pywin32` (`win32api`) | `core/monitor.py` |
| **日志输出** | `threading.Lock` (线程安全写入) | `core/log_manager.py` |

## 3. 目录结构说明

*   **`core/`**: 核心功能模块
    *   `monitor.py`: 负责监听文件事件。
    *   `trackers.py`: 负责获取进程和窗口上下文。
    *   `log_manager.py`: 负责格式化和输出日志。
    *   `config.py`: 配置文件管理。
*   **`logs/`**: 存放 JSON 格式的详细日志文件。
*   **`errors.log`**: 存放系统运行时的错误信息。
