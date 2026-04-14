# Agent 操作指南 (For Agent)

## 核心架構
- **`src/main.py`**: 執行入口。僅負責參數解析與基礎設施初始化。
- **`src/processor.py`**: 分析流程引擎。控制檔案切片迴圈與核心調度。
- **`src/knowledge_manager.py`**: 核心邏輯層。
    - `compress_knowledge()`: 知識精簡。
    - `get_incremental_update()`: 增量提取。
    - `smart_merge()`: 智慧型合併。
- **`src/utils.py`**: 提供 `extract_json` (具備基礎容錯) 與 `parse_size` 工具。

## 工作流規範 (Agent Rules)
1. **分段分析**: 使用 `--range` 與 `--chunk_size` 進行迭代。
2. **日誌查驗**: 若 JSON 解析或合併失敗，請檢查 `data/logs/`。
3. **穩定性控制**: 摘要模組 (`summarizers/`) 必須使用 `SafeDict` 避免因 Key 不存在導致格式化失敗。
4. **Prompt 管理**: 所有 Prompt 應定義於 `configs/prompts.yaml`，避免在代碼中硬編碼。

## 常見指令
- **使用 Ollama 分析**: `python src/main.py --file novel.txt --range 0-50k --chunk_size 5k`
- **使用指定 Prompt 分析**: `python src/main.py --file novel.txt --range 0-10k --prompt epic_analysis`
- **指定 Context 繼續分析**: `python src/main.py --file novel.txt --range 50k-100k --context data/processed/novel_v1.json`
