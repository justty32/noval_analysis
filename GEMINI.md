# GEMINI.md - 小說分析器 (Novel Analysis)

## 專案概述
"小說分析器" 是一個基於 Python 的工具，旨在利用 LiteLLM 分析大型網路小說。該工具特別針對超大型單一 `.txt` 檔案設計，透過字元偏移量 (Character Offset) 進行精確切片分析，解決 LLM 上下文窗口限制。

### 目標架構
- **開發語言:** Python 3.10+
- **核心功能:** 
    - 單一大型檔案讀取與字元範圍切片 (`--range 0-10k`)。
    - 插件化摘要模組 (Summarizers) 用於動態注入背景知識。
    - 自動附加輸出格式要求至 Prompt。
- **整合:** LiteLLM (支援 Gemini, OpenAI, Claude, Ollama 等)。

## 專案結構
- `src/main.py`: 核心執行入口，負責檔案切片與工作流管理。
- `src/analyzer.py`: LiteLLM 封裝，處理與 AI 的通訊。
- `src/storage.py`: 知識庫管理，處理 JSON 資料的更新與儲存。
- `src/summarizers/`: 存放 Python 摘要插件，定義如何將資料轉化為 Prompt 背景及輸出格式。
- `configs/`: 存放 YAML 格式的模型參數與 Prompt 範本。
- `data/processed/`: 存放分析後的結構化結果。

## 建構與執行
1. **安裝依賴**: `pip install litellm pyyaml`
2. **環境變數**: 必須在系統中設定對應的 API KEY (例如 `GEMINI_API_KEY`)。
3. **執行命令**: `python src/main.py --file [路徑] --range [範圍]`

## 開發規範
- **安全性**: 嚴禁將 API KEY 寫入代碼或設定檔。
- **靈活性**: 優先透過修改 `configs/` 或 `src/summarizers/` 調整邏輯，而非修改核心代碼。
- **編碼**: 預設使用 UTF-8，支援透過 `--encoding` 指定。
