import hashlib

import pytest

from loadbox.catalog.approved_apps import ApprovedApps
from loadbox.crypto.hash_verify import verify_hash
from loadbox.handlers.appstore import AppstoreHandler
from loadbox.handlers.aftstore import AftstoreHandler
from loadbox.handlers.health import HealthHandler
from loadbox.handlers.inventory import InventoryHandler
from loadbox.handlers.metrics import MetricsHandler
from loadbox.salts.salt_table import SaltTable, default_table


class _FakeProc:
    def __init__(self, stdout=b"", returncode=0):
        self.stdout = stdout
        self.stderr = b""
        self.returncode = returncode


def _correct_h(file_guid, kid_int, salt):
    h = hashlib.sha256()
    h.update(salt)
    h.update(b":")
    h.update(str(kid_int).encode("utf-8"))
    h.update(b":")
    h.update(file_guid.encode("utf-8"))
    return h.hexdigest()


class TestHealth:
    def test_ok(self):
        result = HealthHandler().handle()
        assert result["status"] == 200
        assert result["body"]["ok"] is True
        assert "uptime_s" in result["body"]


class TestSaltTable:
    def test_default_size(self):
        assert default_table().size() == 8

    def test_get_returns_bytes(self):
        t = SaltTable([b"a", b"b"])
        assert t.get(0) == b"a"
        assert t.get(1) == b"b"

    def test_to_list_copies(self):
        t = SaltTable([b"x"])
        out = t.to_list()
        out.append(b"y")
        assert t.size() == 1


class TestApprovedApps:
    def test_appstore_register_and_lookup(self):
        a = ApprovedApps()
        a.register_appstore("app-1", {"v": 1})
        assert a.lookup_appstore("app-1") == {"v": 1}

    def test_aftstore_register_and_lookup(self):
        a = ApprovedApps()
        a.register_aftstore("file-1", {"size": 100})
        assert a.lookup_aftstore("file-1") == {"size": 100}

    def test_appstore_clear(self):
        a = ApprovedApps()
        a.register_appstore("app-1", {})
        a.clear_appstore()
        assert a.appstore_size() == 0

    def test_aftstore_clear(self):
        a = ApprovedApps()
        a.register_aftstore("file-1", {})
        a.clear_aftstore()
        assert a.aftstore_size() == 0


class TestHashVerify:
    def test_correct_hash_passes(self):
        t = SaltTable([b"my-salt"])
        h = _correct_h("file-1", 0, b"my-salt")
        assert verify_hash("file-1", 0, h, t) is True

    def test_wrong_hash_fails(self):
        t = SaltTable([b"my-salt"])
        assert verify_hash("file-1", 0, "0" * 64, t) is False


class TestAppstoreHandler:
    def test_valid_request_returns_200(self, monkeypatch):
        import loadbox.handlers.appstore as mod
        monkeypatch.setattr(mod, "verify_hash", lambda *a, **kw: True)
        monkeypatch.setattr(mod.subprocess, "run", lambda *a, **kw: _FakeProc(stdout=b"OK"))
        h = AppstoreHandler()
        result = h.handle(file_param="appid-001", kid_param="0", h_param="0" * 64)
        assert result["status"] == 200
        assert result["body"] == b"OK"

    def test_auth_failure_returns_403(self, monkeypatch):
        import loadbox.handlers.appstore as mod
        monkeypatch.setattr(mod, "verify_hash", lambda *a, **kw: False)
        h = AppstoreHandler()
        result = h.handle(file_param="appid-001", kid_param="0", h_param="0" * 64)
        assert result["status"] == 403


class TestAftstoreHandler:
    def test_valid_request_returns_200(self, monkeypatch):
        import loadbox.handlers.aftstore as mod
        monkeypatch.setattr(mod, "verify_hash", lambda *a, **kw: True)
        monkeypatch.setattr(mod.subprocess, "run", lambda *a, **kw: _FakeProc(stdout=b"BIN"))
        h = AftstoreHandler()
        result = h.handle(file_param="fileid-001", kid_param="0", h_param="0" * 64)
        assert result["status"] == 200
        assert result["body"] == b"BIN"

    def test_auth_failure_returns_403(self, monkeypatch):
        import loadbox.handlers.aftstore as mod
        monkeypatch.setattr(mod, "verify_hash", lambda *a, **kw: False)
        h = AftstoreHandler()
        result = h.handle(file_param="fileid-001", kid_param="0", h_param="0" * 64)
        assert result["status"] == 403


class TestMetricsHandler:
    def test_valid_pod_returns_200(self, monkeypatch):
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: _FakeProc(stdout=b"cpu=1"))
        h = MetricsHandler()
        result = h.handle(pod_index=0)
        assert result["status"] == 200

    def test_out_of_range_returns_400(self):
        h = MetricsHandler()
        assert h.handle(pod_index=999)["status"] == 400

    def test_non_int_returns_400(self):
        h = MetricsHandler()
        assert h.handle(pod_index="0")["status"] == 400


class TestInventoryHandler:
    def test_allowed_bucket_returns_200(self, monkeypatch):
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: _FakeProc(stdout=b"a\nb\n"))
        h = InventoryHandler()
        result = h.handle(bucket_name="appstore")
        assert result["status"] == 200
        assert result["body"] == ["a", "b"]

    def test_disallowed_bucket_returns_400(self):
        h = InventoryHandler()
        assert h.handle(bucket_name="../etc")["status"] == 400
