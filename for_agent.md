# Agent 操作指南 (For Agent)

## 核心架構 (feature/optimized-workflow)
- **`src/main.py`**: 執行入口。支援新命令行參數以覆寫設定檔中的分析策略與合併優先級。
- **`src/processor.py`**: 智慧分析引擎。
    - 支援「可選背景分析」，由 `include_context_in_analysis` 配置。
    - 實作「解耦式校驗」，校驗步驟位於主迴圈外部，僅在分析結束後執行。
- **`src/knowledge_manager.py`**: 智慧層。
    - `smart_merge(..., high_priority)`: 支援優先級合併（'incremental' 或 'current'）。
    - `get_incremental_update(..., current_knowledge=None)`: 支援無背景提取。
- **`src/analyzer.py`**: 多模型路由器。基於 `litellm` 的穩定通訊、Token 計數與路由控制。

## 工作流規範 (Agent Rules)
1. **分析模式選擇**: 若要提取精細細節，建議使用 `--no_context`；若要保持故事連貫性，建議使用 `--include_context`。
2. **優先級管理**: 預設使用 `incremental` (增量高優先級)。若發生邏輯矛盾，高優先級資訊將覆蓋低優先級。
3. **終期校驗**: 注意校驗目前僅在 `process_file` 結束後執行。
4. **日誌查驗**: `data/logs/` 目前僅記錄 LLM 的輸出 Response，排除原始 Prompt。

## 常見指令
- **切換至純原文提取**: `python src/main.py --file novel.txt --no_context`
- **指定主知識庫為高優先級**: `python src/main.py --file novel.txt --high_priority current`
- **恢復中斷分析**: `python src/main.py --file novel.txt` (將自動從 `novel_state.json` 恢復偏移量)
