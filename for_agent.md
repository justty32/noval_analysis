# Agent 操作指南 (For Agent)

本專案是一個基於 **LiteLLM** 的小說分析工具，專為超大型單一 `.txt` 檔案進行區塊式掃描設計。

## 核心架構
- **`src/main.py`**: 執行入口。使用 `argparse` 提供靈活參數：
    - `--file`: 小說主檔案路徑。
    - `--range`: 字元範圍偏移量，支援 `10k`, `1m` 等縮寫。
    - `--chunk_size`: 每次傳給 LLM 的字數區塊大小。
    - `--encoding`: 檔案編碼。
    - `--prompt`: 指定要用的 Prompt Key。
    - `--summarizer`: 指定 Python 插件路徑，動態定義背景與輸出格式。
- **`src/summarizers/`**: Python 格式的插件存放處。插件需包含：
    - `summarize(data: dict, template: str) -> str`: 決定如何呈現當前背景知識。
    - `get_output_format() -> str`: (可選) 決定 LLM 輸出的 JSON 格式要求。

## 工作流規範 (Agent Rules)
1. **單一檔案分析**: 使用者會提供大型 `.txt` 檔案，請務必透過 `--range` 指定分析區塊，避免發送過長內容給 LLM。
2. **記憶體安全**: 程式具備流式讀取能力，切勿在代碼中嘗試將檔案一次性讀入記憶體。
3. **迭代式分析**: 每次分析時，建議載入上一次生成的 JSON 作為 `--context`。
4. **安全提醒**: 嚴禁將 API KEY 寫入代碼或設定檔。僅依賴系統環境變數。

## 常見指令
- **第 0 到 5 萬字分析**: `python src/main.py --file novel.txt --range 0-50k`
- **使用角色專注模組分析特定區段**: `python src/main.py --file novel.txt --range 100k-150k --summarizer src/summarizers/character_only.py --output characters_v1.json --prompt analysis_prompt`
- **指定編碼進行分析**: `python src/main.py --file novel.txt --encoding gbk`
