# -*- coding: utf-8 -*-
import time
from datetime import datetime
import psutil
import win32gui
import win32process

class ProcessTracker:
    """进程追踪器 - 获取文件操作的进程信息"""

    def __init__(self, config):
        self.enabled = config.get("advanced.enable_handle_tracking", False)
        self._cache = {}
        self._cache_timeout = config.get("resource_management.handle_cache_timeout", 300)

    def get_process_by_file(self, file_path):
        """通过文件路径获取操作进程（简化版）"""
        # 注意: 完整的文件句柄追踪需要复杂的Windows API调用
        # 这里返回当前前台进程作为近似
        try:
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                return self._get_process_info(pid)
        except Exception:
            pass
        return None

    def _get_process_info(self, pid):
        """获取进程详细信息"""
        now = time.time()
        
        # 检查缓存
        if pid in self._cache:
            timestamp, info = self._cache[pid]
            if now - timestamp < self._cache_timeout:
                return info

        try:
            proc = psutil.Process(pid)
            info = {
                "pid": pid,
                "name": proc.name(),
                "exe": proc.exe(),
                "cmdline": " ".join(proc.cmdline()) if proc.cmdline() else "",
                "username": proc.username(),
                "create_time": datetime.fromtimestamp(proc.create_time()).isoformat()
            }
            
            # 获取父进程信息
            try:
                parent = proc.parent()
                if parent:
                    info["parent_pid"] = parent.pid
                    info["parent_name"] = parent.name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

            self._cache[pid] = (now, info)
            return info
        except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
            return None


class WindowSpy:
    """窗口追踪器 """

    def __init__(self, stats_collector=None):
        self._cache = {}
        self._cache_ttl = 1.0
        self.stats = stats_collector

    def get_active_window_info(self):
        """获取当前前台窗口的详细信息"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return None

            now = time.time()
            if hwnd in self._cache:
                timestamp, data = self._cache[hwnd]
                if now - timestamp < self._cache_ttl:
                    if self.stats:
                        self.stats.record_cache_hit()
                    return data

            if self.stats:
                self.stats.record_cache_miss()

            window_title = win32gui.GetWindowText(hwnd)
            class_name = win32gui.GetClassName(hwnd)
            _, pid = win32process.GetWindowThreadProcessId(hwnd)

            process_name = "Unknown"
            process_path = "Unknown"
            username = "Unknown"
            cmdline = ""
            
            try:
                proc = psutil.Process(pid)
                process_name = proc.name()
                process_path = proc.exe()
                username = proc.username()
                cmdline = " ".join(proc.cmdline()) if proc.cmdline() else ""
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

            info = {
                "window_handle": hex(hwnd),
                "window_title": window_title,
                "window_class": class_name,
                "pid": pid,
                "process_name": process_name,
                "process_path": process_path,
                "username": username,
                "cmdline": cmdline
            }

            self._cache[hwnd] = (now, info)
            return info

        except Exception as e:
            return {"error": str(e)}
