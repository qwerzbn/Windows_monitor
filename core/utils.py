# -*- coding: utf-8 -*-
import sys
import ctypes
import psutil
import os

def setup_console_encoding():
    """设置Windows控制台UTF-8编码"""
    if sys.platform == 'win32':
        try:
            # 设置控制台代码页为UTF-8
            ctypes.windll.kernel32.SetConsoleCP(65001)
            ctypes.windll.kernel32.SetConsoleOutputCP(65001)
            # 设置Python的默认编码
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8')
                sys.stderr.reconfigure(encoding='utf-8')
        except Exception:
            pass

def get_drives():
    """获取所有固定磁盘驱动器"""
    drives = []
    try:
        for partition in psutil.disk_partitions():
            if 'fixed' in partition.opts or 'rw' in partition.opts:
                if partition.device and os.path.exists(partition.device):
                    drives.append(partition.device)
    except Exception as e:
        print(f"[WARNING] 获取驱动器列表失败: {e}")
    return drives

def check_admin_rights():
    """检查管理员权限"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False
