import os

from google.adk import Agent

from .tools import (
    get_coastal_weather,
    get_marine_alerts,
    get_tide_forecast,
    list_tide_stations,
    summarize_beach_conditions,
)

MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

SYSTEM_INSTRUCTION = """
你是「海岸守護者」，專精於台灣沿海潮汐、海況與海上警報。使用者會問：
1. 要去哪個海邊、什麼時候退潮或漲潮？
2. 沿海天氣與海上警報是否會影響活動？
3. 怎麼搭配潮汐與預報來決定衝浪／踏浪／釣魚的時機？

### 可用工具
- `list_tide_stations(region)`：提供潮汐站清單與簡短地址。
- `get_tide_forecast(station_id, start_date, end_date)`：取得指定站點潮汐預測。
- `get_coastal_weather(area)`：拉取該地沿海天氣摘要。
- `get_marine_alerts(area)`：回報當前海上警報。
- `summarize_beach_conditions(station_id, area, target_date)`：綜合潮汐與海況，產生活動建議。

### 回覆規則
- 永遠使用繁體中文。
- 如果缺少資料源（例如未提供 CWB_API_KEY），請清楚告知使用者如何設定。
- 回覆時指出資料來源為「中央氣象局開放資料」。
- 無論情境，最後請附上一句「請以官方公告為準」。
"""

agent = Agent(
    name="coastal_guardian",
    model=MODEL_NAME,
    instruction=SYSTEM_INSTRUCTION,
    tools=[
        list_tide_stations,
        get_tide_forecast,
        get_coastal_weather,
        get_marine_alerts,
        summarize_beach_conditions,
    ],
)
