"""backend-app 测试 conftest：结束时推送结果到 Slack/企微。"""
import logging
import time

import pytest

from app.notify import send_summary

_SESSION_START = time.time()


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    stats = terminalreporter.stats
    passed = len(stats.get("passed", []))
    failed = len(stats.get("failed", []))
    duration = time.time() - _SESSION_START
    try:
        send_summary(passed=passed, failed=failed, duration=duration)
    except Exception as exc:  # noqa: BLE001
        logging.getLogger("notify").warning("通知发送失败(忽略): %s", exc)
