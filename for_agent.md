# Agent 操作指南 (For Agent)

## 核心架構
- **`src/main.py`**: 僅負責初始化與參數解析。
- **`src/processor.py`**: 智慧分析引擎。實作「語義感知切片」與「斷點恢復」。
- **`src/analyzer.py`**: 多模型路由器。基於 `litellm` 支援重試、Token 統計與任務路由。
- **`src/knowledge_manager.py`**: 核心智慧層。
    - `smart_merge()`: 基於 One-shot 規則的資料合併。
    - `validate_consistency()`: 定期邏輯衝突檢測。
    - `compress_knowledge()`: 基於 Token 的結構化壓縮。
- **`src/utils.py`**: 基礎工具。包含深度修復 JSON、原子寫入與統一格式日誌。

## 工作流規範 (Agent Rules)
1. **切片管理**: 優先使用 `chunk_size` 配合語義切片，確保分析塊不中斷句子。
2. **Token 感知**: 隨時監控 `token_threshold`，避免 Context 溢出。
3. **多模型協作**:
    - **Extraction**: 快模型 (如 gemma3:1b)。
    - **Merge/Validate**: 高品質模型 (如 gemini-1.5-pro, qwen2.5:14b+)。
4. **一致性維護**: 每分析 10-20 個 Chunk 必須手動觸發一次邏輯檢查。
5. **儲存安全**: 嚴禁在未透過 `atomic_save_json` 的情況下覆蓋關鍵 JSON 檔。

## 常見指令
- **恢復分析**: `python src/main.py --file novel.txt` (若存在 `novel_state.json` 將自動偵測)
- **多模型配置**: 在 `configs/settings.yaml` 中配置 `models` 映射表。
- **指定 Prompt 校驗**: `python src/main.py --file novel.txt --prompt epic_analysis`
