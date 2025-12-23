# -*- coding: utf-8 -*-
"""
File monitoring system main entry point
"""
import time
import os
import sys
import socket
import traceback
import win32api
from watchdog.observers import Observer

from core.config import ConfigManager
from core.utils import get_drives, check_admin_rights
from core.stats import StatisticsCollector
from core.trackers import ProcessTracker, WindowSpy
from core.log_manager import ErrorLogger, LogEngine
from core.processor import EventBatchProcessor
from core.monitor import MonitorHandler
from core.upload_detector import UploadDetector
from core.file_dialog_detector import get_file_dialog_detector
from core.browser_file_monitor import get_browser_file_monitor


def main():
    print("\n" + "=" * 100)
    print(" [MONITOR] Windows File Monitoring System v3.0")
    print("=" * 100 + "\n")

    if not check_admin_rights():
        print("[WARNING] Not running as administrator")
        print("          Some system directories may not be monitored\n")

    config_mgr = ConfigManager()
    
    error_logger = ErrorLogger(config_mgr)
    stats_collector = StatisticsCollector(config_mgr)
    logger_engine = LogEngine(config_mgr)
    batch_processor = EventBatchProcessor(config_mgr, logger_engine, stats_collector)
    window_spy = WindowSpy(stats_collector)
    process_tracker = ProcessTracker(config_mgr)
    
    upload_detector = None
    if config_mgr.get("upload_detection.enabled", True):
        upload_detector = UploadDetector(config_mgr, stats_collector)
        print("[UPLOAD] Upload detection: Enabled")
    else:
        print("[UPLOAD] Upload detection: Disabled")
    
    # 检查管理员权限（重要！）
    import ctypes
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if is_admin:
            print("✅ [ADMIN] 以管理员权限运行")
        else:
            print("⚠️  [ADMIN] 未以管理员权限运行!")
            print("⚠️  [ADMIN] BrowserFileMonitor 可能无法检测文件访问")
            print("⚠️  [ADMIN] 建议使用 start_admin.bat 以管理员身份启动")
    except Exception:
        print("⚠️  [ADMIN] 无法检查管理员权限")
    
    
    try:
        browser_monitor = get_browser_file_monitor(
            config=config_mgr,
            stats=stats_collector,
            event_callback=batch_processor.add_event,
            error_logger=error_logger
        )
        print("[BROWSER_MONITOR] Browser file access monitoring: Started")
    except Exception as e:
        print(f"[BROWSER_MONITOR] Failed to start: {e}")
        browser_monitor = None

    event_handler = MonitorHandler(
        config_mgr,
        batch_processor,
        window_spy,
        process_tracker,
        error_logger,
        stats_collector,
        upload_detector
    )
    
    # Initialize FileDialogDetector with event callback AFTER MonitorHandler
    try:
        file_dialog_detector = get_file_dialog_detector(event_callback=batch_processor.add_event)
        file_dialog_detector.start_monitoring(interval=0.5)
        print("[FILE_DIALOG] File dialog detection: Enabled")
    except Exception as e:
        print(f"[FILE_DIALOG] Failed to start: {e}")
        file_dialog_detector = None

    observer = Observer()

    drives = get_drives()
    print(f"[DRIVES] Detected drives: {', '.join(drives)}")
    print(f"[USER] Current user: {win32api.GetUserName()}")
    print(f"[HOST] Hostname: {socket.gethostname()}")
    print(f"[LOGS] Log directory: {os.path.abspath(logger_engine.log_dir)}")
    print(f"[ERROR] Error log: {os.path.abspath(error_logger.error_log_file)}")
    print()

    print("[CONFIG] Configuration:")
    print(f"   Batch processing: {'Enabled' if config_mgr.get('monitor_settings.batch_processing_enabled') else 'Disabled'}")
    print(f"   Batch size: {config_mgr.get('monitor_settings.batch_size')}")
    print(f"   Debounce time: {config_mgr.get('monitor_settings.debounce_seconds')}s")
    print(f"   Same file cooldown: {config_mgr.get('monitor_settings.same_file_cooldown')}s")
    print(f"   Full paths: {'Yes' if config_mgr.get('log_enrichment.show_full_paths') else 'No'}")
    print(f"   Statistics: {'Enabled' if config_mgr.get('advanced.enable_statistics') else 'Disabled'}")
    print()

    excluded_paths_count = len(config_mgr.get('filters.excluded_paths', []))
    excluded_files_count = len(config_mgr.get('filters.excluded_filenames', []))
    excluded_exts_count = len(config_mgr.get('filters.excluded_extensions', []))
    included_exts_count = len(config_mgr.get('filters.included_extensions', []))

    print("[FILTERS] Filter rules:")
    print(f"   Excluded paths: {excluded_paths_count}")
    print(f"   Excluded files: {excluded_files_count}")
    print(f"   Excluded extensions: {excluded_exts_count}")
    print(f"   Included extensions: {included_exts_count}")
    print()

    for drive in drives:
        try:
            observer.schedule(event_handler, drive, recursive=True)
            print(f"[OK] Monitoring: {drive}")
        except Exception as e:
            print(f"[ERROR] Cannot monitor {drive}: {e}")
            error_logger.log_error("drive_monitor", f"Cannot monitor {drive}", e)

    print("\n" + "=" * 100)
    print("[RUNNING] System running... (Press Ctrl+C to stop)")
    print("=" * 100 + "\n")

    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n[SHUTDOWN] Stopping system...")
        observer.stop()
        batch_processor.shutdown()

        if stats_collector.enabled:
            print("\n[STATISTICS] Final statistics:")
            print(f"   Total events: {stats_collector.total_events}")
            print(f"   Runtime: {(time.time() - stats_collector.start_time) / 60:.1f} minutes")

            error_stats = error_logger.get_statistics()
            if error_stats:
                print("\n[ERRORS] Error statistics:")
                for error_type, count in error_stats.items():
                    print(f"   {error_type}: {count}")

    observer.join()
    print("\n[STOPPED] System stopped\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[FATAL] System error: {e}")
        traceback.print_exc()
        sys.exit(1)