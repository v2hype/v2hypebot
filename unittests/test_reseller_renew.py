"""Unit tests for instant reseller panel renewal across all panel clients & bot UI."""

from __future__ import annotations

import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.services.panels.base import UserNotFound
from app.services.panels.hmpanel import HMPanelClient
from app.services.panels.marzban import MarzbanClient
from app.services.panels.nova import NovaClient
from app.services.panels.pasarguard import PasarguardClient
from app.texts import reseller as texts


class _FakeResp:
    def __init__(self, status: int, data):
        self.status = status
        self._data = data
        self.ok = 200 <= status < 300

    def json_or_none(self):
        return self._data


def _fake_panel(panel_type: str, base_url: str = "https://panel.example.com"):
    return SimpleNamespace(
        id=1,
        type=panel_type,
        name=f"{panel_type}-test",
        base_url=base_url,
        is_active=True,
        extra={},
        username="admin",
        password_enc="",
    )


def _fake_app():
    return SimpleNamespace(
        cipher=SimpleNamespace(decrypt=lambda s: s),
        config=SimpleNamespace(tz="Asia/Tehran"),
        http=None,
    )


class TestResellerRenewClients(unittest.IsolatedAsyncioTestCase):
    async def test_marzban_renew_ok(self):
        c = MarzbanClient(_fake_panel("marzban"), _fake_app())
        c._call = AsyncMock(return_value=_FakeResp(200, 12345))
        c._expect = lambda resp, op, *codes: resp.json_or_none()
        res = await c.renew_admin("ali_reseller", data_limit_bytes=10 * 1024**3)
        self.assertEqual(res.username, "ali_reseller")
        c._call.assert_awaited_once_with("GET", "/api/admin/usage/ali_reseller")

    async def test_marzban_renew_not_found(self):
        c = MarzbanClient(_fake_panel("marzban"), _fake_app())
        c._call = AsyncMock(return_value=_FakeResp(404, {"detail": "not found"}))
        with self.assertRaises(UserNotFound):
            await c.renew_admin("ghost")

    async def test_pasarguard_renew_adds_quota_and_enables(self):
        c = PasarguardClient(_fake_panel("pasarguard"), _fake_app())
        calls = []

        async def fake_call(method, path, params=None, json_body=None):
            calls.append((method, path, json_body))
            if method == "GET":
                return _FakeResp(
                    200,
                    {
                        "admins": [
                            {
                                "username": "pg_user",
                                "data_limit": 50 * 1024**3,
                                "used_traffic": 20 * 1024**3,
                                "status": "disabled",
                                "permission_overrides": {"max_users": 10},
                            }
                        ]
                    },
                )
            return _FakeResp(200, {"ok": True})

        c._call = fake_call
        c._expect = lambda resp, op, *codes: resp.json_or_none()
        add_bytes = 30 * 1024**3
        res = await c.renew_admin("pg_user", data_limit_bytes=add_bytes, users_limit=25)
        self.assertEqual(res.data_limit_bytes, 80 * 1024**3)
        self.assertEqual(res.users_limit, 25)
        put_method, put_path, put_body = calls[1]
        self.assertEqual((put_method, put_path), ("PUT", "/api/admin/pg_user"))
        self.assertFalse(put_body["is_disabled"])
        self.assertEqual(put_body["status"], "active")
        self.assertEqual(put_body["data_limit"], 80 * 1024**3)
        self.assertEqual(put_body["permission_overrides"]["max_users"], 25)

    async def test_hmpanel_renew_updates_balance_clients_and_expiry(self):
        c = HMPanelClient(_fake_panel("hmpanel"), _fake_app())
        c._find_admin = AsyncMock(return_value={"id": "hm-42", "username": "hm_user"})
        calls = []

        async def fake_call(method, path, params=None, json_body=None, timeout_s=None):
            calls.append((method, path, json_body))
            if method == "GET":
                return _FakeResp(200, {"id": "hm-42", "balance": 10 * 1024**3})
            return _FakeResp(200, {"ok": True})

        c._call = fake_call
        c._expect = lambda resp, op, *codes: resp.json_or_none()
        exp = datetime.now(timezone.utc) + timedelta(days=30)
        res = await c.renew_admin("hm_user", data_limit_bytes=20 * 1024**3, users_limit=15, expire_at=exp)
        self.assertEqual(res.data_limit_bytes, 30 * 1024**3)
        patch_method, patch_path, patch_body = calls[1]
        self.assertEqual(patch_method, "PATCH")
        self.assertTrue(patch_path.endswith("/admins/hm-42"))
        self.assertEqual(patch_body["status"], "active")
        self.assertEqual(patch_body["balance"], 30 * 1024**3)
        self.assertEqual(patch_body["maxClients"], 15)
        self.assertGreater(patch_body["expiryTime"], 0)

    async def test_nova_renew_adds_limit_and_activates(self):
        c = NovaClient(_fake_panel("nova"), _fake_app())
        c._find_admin_row = AsyncMock(
            return_value={"id": 7, "username": "nv_user", "dataLimit": 40 * 1024**3, "usedBytes": 12 * 1024**3}
        )
        c._obj = AsyncMock(return_value={"ok": True})
        res = await c.renew_admin("nv_user", data_limit_bytes=20 * 1024**3, users_limit=30)
        self.assertEqual(res.data_limit_bytes, 60 * 1024**3)
        c._obj.assert_awaited_once()
        args = c._obj.await_args.args
        kwargs = c._obj.await_args.kwargs
        self.assertEqual(args[0], "POST")
        self.assertEqual(args[1], "/panel/api/admins/edit/7")
        self.assertEqual(kwargs["json_body"]["status"], "active")
        self.assertEqual(kwargs["json_body"]["dataLimit"], 60 * 1024**3)

    def test_renew_texts_format_cleanly(self):
        r1 = texts.RENEW.format(
            title="نمایندگی طلایی",
            plan="طلایی ۱۰۰ گیگ",
            username="ali12",
            traffic="۱۰۰ گیگ",
            users="۵۰ کاربر",
            current="۱۴۰۵/۱۰/۱۰",
            days="۳۰",
            new="۱۴۰۵/۱۱/۱۰",
            price="۵۰۰,۰۰۰ تومان",
            discount_line="",
            final="۵۰۰,۰۰۰ تومان",
        )
        self.assertIn("طلایی ۱۰۰ گیگ", r1)
        r2 = texts.RENEWED.format(
            title="طلایی ۱۰۰ گیگ",
            url="https://panel.example.com",
            username="ali12",
            password="secret",
            traffic="۱۰۰ گیگ",
            users="۵۰ کاربر",
            days="۳۰",
            expires="۱۴۰۵/۱۱/۱۰",
            sync_status=texts.RENEW_SYNC_OK,
            amount="۵۰۰,۰۰۰ تومان",
            code="INV-123",
        )
        self.assertIn("secret", r2)
        self.assertIn("INV-123", r2)


if __name__ == "__main__":
    unittest.main()
