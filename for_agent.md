# Agent 操作指南 (For Agent)

## 核心架構
- **`src/main.py`**: 執行入口。負責切片調度與基礎設施。
- **`src/knowledge_manager.py`**: 核心邏輯層。
    - `compress_knowledge()`: 當 `{current_knowledge}` 太大時，呼叫 LLM 精簡內容。
    - `get_incremental_update()`: 要求 LLM 只輸出本章節的「變動與新增」。
    - `smart_merge()`: 使用 LLM 將增量 JSON 併入現有知識庫。
- **`data/logs/`**: 自動記錄每次 LLM 呼叫的原始 Prompt 與 Response。

## 工作流規範 (Agent Rules)
1. **分段分析**: 使用 `--range` 指定區塊，配合 `--chunk_size` 進行迭代。
2. **日誌查驗**: 如果 JSON 解析失敗，請檢查 `data/logs/` 下最新產生的日誌文件以釐清原因。
3. **本地模型**: 支援 Ollama，在 `configs/settings.yaml` 中設定 `ollama_url` 與對應模型名稱。

## 常見指令
- **使用 Ollama 分析**: `python src/main.py --file novel.txt --range 0-50k --chunk_size 5k`
- **指定 Context 繼續分析**: `python src/main.py --file novel.txt --range 50k-100k --context data/processed/novel_v1.json`
