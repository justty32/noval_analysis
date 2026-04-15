# 小說分析器 (Novel Analysis)

專為處理超大型單一 `.txt` 小說設計，透過優化工作流、智慧合併與終期一致性校驗維護精確知識庫。

## 核心功能 (feature/optimized-workflow)
- **語義感知智慧切片**: 自動尋找句末標點或換行，避免語意斷裂。
- **靈活分析策略**: 支援「純原文提取」或「背景引導」模式。
- **優先級合併機制**: 在合併新舊知識時，可自定義來源優先級（新資訊或舊資訊優先）。
- **解耦式一致性校驗**: 將深度邏輯檢查移至分析終期，提高分析速度。
- **精簡化日誌系統**: 僅紀錄 LLM 輸出 Response，節省儲存空間。
- **結構化資料管理**: 自動忽略實際數據 (.txt, .json)，但保留專案目錄結構。
- **隱私檔案規則**: 自動忽略所有以 `_private` 結尾的檔案（例如 `config_private.yaml`），方便本地私有配置。

## 專案結構
```text
novel_analysis/
├── prompts/            # 通用的 Prompt 範本 (如 common.yaml)
├── tasks/              # 通用的分析任務定義 (如 epic_task.yaml)
├── data/               # 數據目錄 (僅目錄結構由 Git 追蹤，內容被忽略)
│   ├── raw/            # 存放原始小說文本 (.txt)
│   ├── processed/      # 存放分析結果 (.json) 與斷點狀態
│   └── logs/           # 存放 LLM 輸出日誌 (.json)
├── src/                # 核心 Python 程式碼
│   ├── main.py         # 執行入口
│   ├── processor.py    # 分析流程引擎 (智慧切片、斷點、終期校驗)
│   ├── analyzer.py     # 通訊封裝 (LiteLLM, 模型路由, Token 追蹤)
│   ├── knowledge_manager.py # 智慧層 (提取、優先級合併、校驗)
│   ├── storage.py      # 資料安全存儲 (原子寫入)
│   ├── utils.py        # 通用工具 (JSON 修復)
│   └── summarizers/    # 摘要模組
└── requirements.txt    # 依賴清單 (litellm, pyyaml)
```

## 最近更新 (2026.04.15)
- **工作流革新**: 完成「純原文分析 -> 優先級合併 -> 終判校驗」的一站式模式。
- **多參數 CLI 支援**: 新增 `--no_context`、`--include_context` 與 `--high_priority` 命令列控制項。
- **隱私與結構**: 建立結構化目錄規範，並加入 `*_private.*` 自動忽略規則以保護本地私有配置。

## 快速開始
1. **安裝依賴**: `pip install litellm pyyaml`
2. **準備檔案**: 將小說放至 `data/raw/`。
3. **執行分析 (純原文模式)**:
    ```bash
    # 使用新資訊為高優先級，並在分析結束後進行一致性校驗
    python src/main.py --file data/raw/novel.txt --range 0-100k --chunk_size 5k --no_context --high_priority incremental
    ```
4. **恢復分析**:
    ```bash
    python src/main.py --file data/raw/novel.txt
    ```
