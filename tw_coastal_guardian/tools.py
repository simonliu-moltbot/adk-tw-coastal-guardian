import os
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

CWB_BASE = "https://opendata.cwb.gov.tw/api/v1/rest/datastore"

def _get_cwb_api_key() -> Optional[str]:
    key = os.getenv("CWB_API_KEY")
    if not key:
        logger.warning("CWB_API_KEY is not set. Data requests will be blocked.")
    return key


def _fetch_cwb_data(dataset_id: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    key = _get_cwb_api_key()
    if not key:
        return None

    url = f"{CWB_BASE}/{dataset_id}"
    payload = {"Authorization": key, **params}

    try:
        response = requests.get(url, params=payload, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        logger.error("Failed to reach CWB dataset %s: %s", dataset_id, exc)
        return None


def _parse_tide_entries(raw: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not raw:
        return []

    locations = raw.get("records", {}).get("locations", {}).get("location", [])
    if not locations:
        return []

    station = locations[0]
    tides = station.get("tide", [])
    parsed = []
    for entry in tides:
        parsed.append({
            "time": entry.get("time"),
            "height": entry.get("height"),
            "type": entry.get("type"),
        })
    return parsed


def list_tide_stations(region: Optional[str] = None) -> str:
    """List tide stations (CWB O-A0003-001)."""
    data = _fetch_cwb_data("O-A0003-001", {"format": "JSON", "limit": 500})
    if not data:
        return "無法取用潮汐站資料，請先設定 CWB_API_KEY。"

    stations = data.get("records", {}).get("locations", [{}])[0].get("location", [])
    if not stations:
        return "目前查無潮汐站資料。"

    region_token = region.replace("台", "臺").strip() if region else ""
    filtered = []
    for item in stations:
        county = item.get("county", "").replace("台", "臺")
        if region_token and region_token not in county and region_token not in item.get("stationName", ""):
            continue
        filtered.append(item)

    if not filtered:
        return f"找不到符合 '{region}' 的潮汐站。"

    lines = ["📍 可查詢的潮汐站："]
    for item in filtered[:8]:
        lines.append(
            f"- {item.get('stationName')} ({item.get('county')} {item.get('township')}): {item.get('stationAddress', '地址未公開')}"
        )
    if len(filtered) > 8:
        lines.append(f"...還有 {len(filtered) - 8} 個站點。")
    lines.append("請用 stationId 調用 get_tide_forecast。")
    return "\n".join(lines)


def get_tide_forecast(
    station_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> str:
    """Return tide predictions for a station in the next few days."""
    today = datetime.now()
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else today
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else today + timedelta(days=3)

    time_fmt = "%Y-%m-%d %H:%M:00"
    params = {
        "stationId": station_id,
        "timeFrom": start.replace(hour=0, minute=0, second=0).strftime(time_fmt),
        "timeTo": end.replace(hour=23, minute=59, second=0).strftime(time_fmt),
        "format": "JSON",
    }
    raw = _fetch_cwb_data("O-A0003-001", params)
    entries = _parse_tide_entries(raw)
    if not entries:
        return f"無法取得 {station_id} 的潮汐資料。"

    summary = [f"📈 {station_id} 潮汐預測（{start.strftime('%m/%d')} ~ {end.strftime('%m/%d')}）" ]
    for entry in entries[:6]:
        summary.append(f"- {entry['time']}：{entry['height']} m ({entry['type']})")
    if len(entries) > 6:
        summary.append(f"...剩餘 {len(entries) - 6} 筆潮汐資料，可按需查詢。")
    summary.append("提示：潮汐高低差大，靠近滿潮前後 1h 將漲幅最快。")
    return "\n".join(summary)


def get_coastal_weather(area: str) -> str:
    """Fetch coastal weather forecast (CWB F-C0032-001)."""
    params = {"locationName": area, "format": "JSON"}
    data = _fetch_cwb_data("F-C0032-001", params)
    if not data:
        return "無法取得沿海天氣資料，請確認 CWB_API_KEY。"

    locations = data.get("records", {}).get("locations", {}).get("location", [])
    if not locations:
        return f"找不到 '{area}' 的沿海天氣資料。"

    location = locations[0]
    elements = location.get("weatherElement", [])
    lines = [f"🌤️ {area} 沿海天氣預報："]
    for elem in elements:
        name = elem.get("description") or elem.get("elementName")
        for time_block in elem.get("time", [])[:2]:
            start = time_block.get("startTime")
            end = time_block.get("endTime")
            desc = time_block.get("elementValue", [])
            if desc:
                desc_text = ", ".join(v.get("value", "") + v.get("measures", "") for v in desc if v)
            else:
                desc_text = time_block.get("parameter", {}).get("parameterName", "--")
            lines.append(f"- {name} ({start} ~ {end})：{desc_text}")
    return "\n".join(lines)


def get_marine_alerts(area: Optional[str] = None) -> str:
    """Return active marine warnings (CWB O-A0058-001)."""
    params = {"format": "JSON"}
    raw = _fetch_cwb_data("O-A0058-001", params)
    if not raw:
        return "無法取得海上警報資料。"

    locations = raw.get("records", {}).get("locations", {}).get("location", [])
    if not locations:
        return "目前沒有海上警報。"

    alerts = []
    for loc in locations:
        county = loc.get("county", "")
        if area and area not in county and area not in loc.get("loc_name", ""):
            continue
        for warning in loc.get("warning", []):
            alerts.append(
                f"{warning.get('warningId')} {warning.get('warningName')}：{warning.get('startTime')} ~ {warning.get('endTime')}".strip()
            )
    if not alerts:
        return f"{area or '目前'} 沒有海上警報。"
    return "☔️ 當前海上警報：\n" + "\n".join(alerts)


def summarize_beach_conditions(
    station_id: str,
    area: Optional[str] = None,
    target_date: Optional[str] = None,
) -> str:
    """Combine tide + weather to suggest beach conditions."""
    tide_text = get_tide_forecast(
        station_id,
        start_date=target_date,
        end_date=target_date or datetime.now().strftime("%Y-%m-%d"),
    )
    weather_text = get_coastal_weather(area or station_id)
    return "🏖️ 海岸活動建議：\n" + tide_text + "\n" + weather_text
