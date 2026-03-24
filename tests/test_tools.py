import os

from tw_coastal_guardian import tools


def test_list_tide_stations_handles_missing_key(monkeypatch):
    monkeypatch.delenv("CWB_API_KEY", raising=False)
    assert "CWB_API_KEY" in tools.list_tide_stations()


def test_get_marine_alerts_without_credentials(monkeypatch):
    monkeypatch.delenv("CWB_API_KEY", raising=False)
    result = tools.get_marine_alerts()
    assert "無法取得" in result or "目前" in result
