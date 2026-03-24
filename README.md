# 🌊 海岸守護者 (Coastal Guardian)

**繁體中文簡介**
海岸守護者是一個基於 Google ADK 的台灣沿海潮汐與海況小幫手。它整理中央氣象局的潮汐、沿海天氣與海上警報資訊，告訴你什麼時候適合踏浪、衝浪或親水活動，還能快速提供海邊站點資訊。

**English Overview**
Coastal Guardian is a Google ADK agent that helps you plan coastal outings in Taiwan. It fuses tide predictions, coastal forecasts, and maritime alerts from the Central Weather Administration so you know when the surf is calm, the tide is high, or a warning is active.

## 🔍 核心功能 / Core Features
- 提供潮汐站列表、地址與簡單說明。
- 查詢特定潮汐站的未來潮位與高低潮時間。
- 撈取指定地區沿海天氣預報摘要。
- 回報目前海上警報（如大雨、海嘯、強風）。
- 綜合潮汐與天氣，產生海邊活動建議。

## ⚙️ 設定說明 / Setup
1. 建立虛擬環境並安裝套件：
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. 設定必要的環境變數：
   - `GOOGLE_API_KEY`: 用於 Google ADK 與 Gemini 語言模型。
   - `CWB_API_KEY`: 取自中央氣象局開放資料平台，用來撈取潮汐、海況與警報資料。

3. 選擇執行方式：
   - Web UI（開發）：`make dev`
   - Docker 容器：`make build` → `make run`

## 🚀 使用方式 / Usage
- `make dev`：本地啟動 `adk web` 並自動重新載入代理。
- `make run`：將 .env 映射進 Docker，並啟動 ADK Web（監聽 8000）。
- `python -m tw_coastal_guardian.main`：進入 CLI 模式 

## 🧰 工具函式 / Tools
| 函式 | 說明 |
| --- | --- |
| `list_tide_stations(region)` | 列出台灣潮汐站清單，可指定縣市。 |
| `get_tide_forecast(station_id, start_date, end_date)` | 回傳指定站的潮位預測。 |
| `get_coastal_weather(area)` | 拉取沿海天氣預報（F-C0032-001）。 |
| `get_marine_alerts(area)` | 呈現目前海上警報（O-A0058-001）。 |
| `summarize_beach_conditions(station_id, area, target_date)` | 結合潮汐與天氣提供海邊活動建議。 |

## 📦 組建與部署 / Build & Deploy
- `make build`：建構 `python:3.11-slim` 映像，並安裝所有依賴。
- `make run`：啟動 Docker 容器，預設聆聽 8000，並載入 `.env`。

提示：若要在 GitHub Actions 部署此 ADK，可在 Secrets 中設定 `GOOGLE_API_KEY` 和 `CWB_API_KEY`，再觸發 `make build` 及 `docker push` 流程。
