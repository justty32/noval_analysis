# GEMINI.md - 小說分析器 (Novel Analysis)

## 專案概述
"小說分析器" 是一個基於 Python 的工具，旨在利用 LLM (LiteLLM/Gemini/Ollama) 分析大型網路小說。該工具透過字元偏移量進行精確切片分析，並採用漸進式知識庫更新策略。

### 目標架構
- **開發語言:** Python 3.10+
- **核心功能:** 
    - 單一大型檔案讀取與字元範圍切片 (`--range 0-10k`)。
    - **知識管理:** 具備背景精簡 (Compress)、增量提取 (Extract) 與智能合併 (Smart Merge) 功能。
    - **日誌記錄:** 所有 LLM 原始輸入與輸出均記錄於 `data/logs/`。
    - **本地支援:** 支援 Ollama API (如 Qwen2.5/Qwen3/Gemma)。
- **整合:** LiteLLM / 原生 API 調用。

## 專案結構
- `src/main.py`: 執行入口，負責參數解析與組件初始化。
- `src/processor.py`: 核心流程調度器，負責檔案切片循環與分析邏輯。
- `src/analyzer.py`: LLM 通訊封裝 (支援 Gemini 原生 API 與 Ollama)。
- `src/knowledge_manager.py`: 處理背景精簡、增量提取與智能合併邏輯。
- `src/storage.py`: 知識庫 JSON 儲存與簡易合併備援。
- `src/utils.py`: 通用工具函數 (JSON 提取、大小解析、模組載入)。
- `src/summarizers/`: 摘要插件，定義背景呈現方式。
- `data/logs/`: 存放 LLM 原始呼叫日誌。

## 開發規範
- **記憶體安全**: 嚴禁一次性讀入全檔案。
- **數據一致性**: 優先使用 `KnowledgeManager.smart_merge` 確保 JSON 知識庫的邏輯正確。
- **穩定性**: 摘要格式化應具備容錯機制 (如 `SafeDict`)。
- **安全性**: 嚴禁將 API KEY 寫入代碼或設定檔。
