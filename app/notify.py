"""测试结果通知：支持企业微信群机器人 & Slack incoming webhook。
环境变量：WECOM_WEBHOOK / SLACK_WEBHOOK。
"""
import logging
import os

import requests

logger = logging.getLogger("notify")


def _send_wecom(webhook, title, body):
    try:
        r = requests.post(webhook, json={
            "msgtype": "markdown", "markdown": {"content": f"### {title}\n{body}"},
        }, timeout=10)
        return r.json().get("errcode") == 0
    except Exception as exc:  # noqa: BLE001
        logger.warning("企微发送异常: %s", exc)
        return False


def _send_slack(webhook, title, body):
    try:
        r = requests.post(webhook, json={"text": f"*{title}*\n{body}", "mrkdwn": True}, timeout=10)
        return r.ok
    except Exception as exc:  # noqa: BLE001
        logger.warning("Slack 发送异常: %s", exc)
        return False


def send_summary(passed, failed, duration):
    status = "✅ 通过" if failed == 0 else "❌ 有失败"
    body = f"- 通过: {passed}\n- 失败: {failed}\n- 耗时: {duration:.2f}s"
    logger.info("通知摘要: 后端 CI %s\n%s", status, body)
    if os.getenv("WECOM_WEBHOOK"):
        _send_wecom(os.getenv("WECOM_WEBHOOK"), f"后端接口测试 {status}", body)
    if os.getenv("SLACK_WEBHOOK"):
        _send_slack(os.getenv("SLACK_WEBHOOK"), f"backend-app 接口测试 {status}", body)
