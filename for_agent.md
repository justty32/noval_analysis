# Agent 操作指南 (For Agent)

## 核心架構 (feature/optimized-workflow)
- **`src/main.py`**: 執行入口。支援新命令行參數以覆寫設定檔中的分析策略與合併優先級。
- **`src/processor.py`**: 智慧分析引擎。實作「語義感知切片」、「解耦式校驗」與「斷點恢復」。
- **`src/knowledge_manager.py`**: 智慧層。實作「優先級合併」與「可選背景分析」。
- **`src/analyzer.py`**: 多模型路由器。基於 `litellm` 的穩定通訊與任務導向的模型調度。

## 目錄規範
- **輸入數據**: 應存放於 `data/raw/`。
- **輸出數據**: 應存放於 `data/processed/`。
- **日誌記錄**: 應存放於 `data/logs/` (僅記錄 Response)。
- **通用 Prompt**: 應存放於 `prompts/`。
- **通用任務**: 應存放於 `tasks/`。

## 工作流規範 (Agent Rules)
1. **隱私檔案**: 任何涉及本地 API 金鑰、私有 Prompt 或測試腳本的檔案，應以 `_private` 結尾命名（例如 `test_private.py`, `my_settings_private.yaml`），這將受到 `.gitignore` 自動忽略。
2. **分析模式**:
    - `--no_context`: 純原文提取，減少 Token 並避免背景干擾。
    - `--include_context`: 攜帶背景摘要進行增量分析。
3. **優先級管理**: 預設使用 `incremental` (增量高優先級)。
4. **目錄結構管理**: 在 GitHub 提交時，請確保各數據子目錄包含 `.gitkeep` 檔案，以維持空目錄結構。

## 常見指令
- **切換至純原文提取**: `python src/main.py --file data/raw/novel.txt --no_context`
- **指定主知識庫為高優先級**: `python src/main.py --file data/raw/novel.txt --high_priority current`
- **恢復分析**: `python src/main.py --file data/raw/novel.txt`
