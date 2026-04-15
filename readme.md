# 小說分析器 (Novel Analysis)

專為處理超大型單一 `.txt` 小說設計，透過優化工作流、智慧合併與終期一致性校驗維護精確知識庫。

## 核心功能 (feature/optimized-workflow)
- **語義感知智慧切片**: 自動尋找句末標點或換行，避免語意斷裂。
- **靈活分析策略**: 支援「純原文提取」或「背景引導」模式，可有效控管 Token 並減少干擾。
- **優先級合併機制**: 在合併新舊知識時，可自定義來源優先級（新資訊或舊資訊優先）。
- **解耦式一致性校驗**: 將深度邏輯檢查移至分析終期，兼顧分析速度與最終資料品質。
- **精簡化日誌系統**: 僅紀錄 LLM 輸出 Response，節省儲存空間且便於查閱結果。
- **斷點恢復與原子寫入**: 自動紀錄分析狀態 (Checkpointing)，確保資料在意外中斷後仍能安全恢復。

## 專案結構
```text
novel_analysis/
├── configs/            # 模型參數、任務路由與 Prompt 範本
├── data/               # 資料夾 (被 .gitignore)
│   ├── processed/      # 存放已分析 JSON、分析狀態與版本備份
│   └── logs/           # 存放 LLM 原始輸出 Response (JSON)
├── src/                # 核心代碼
│   ├── main.py         # 執行入口與 CLI 參數解析
│   ├── processor.py    # 分析引擎 (智慧切片、斷點、終期校驗)
│   ├── analyzer.py     # 通訊封裝 (LiteLLM, 模型路由, Token 追蹤)
│   ├── knowledge_manager.py # 智慧層 (提取、優先級合併、校驗)
│   ├── storage.py      # 資料安全存儲 (原子寫入)
│   ├── utils.py        # 通用工具 (JSON 深度修復)
│   └── summarizers/    # 摘要模組
└── requirements.txt    # 依賴清單 (litellm, pyyaml)
```

## 最近更新 (2026.04.15)
- **去背景化分析**: 分析章節時不需攜帶現有知識庫，大幅節省 Token 並提升細節提取力。
- **多參數 CLI 支援**: 新增 `--no_context`、`--include_context` 與 `--high_priority` 命令列控制項。
- **日誌容量優化**: 修改日誌邏輯，排除 Prompt 紀錄，僅保留 Response。

## 快速開始
1. **安裝依賴**: `pip install litellm pyyaml`
2. **執行分析 (純原文模式)**:
    ```bash
    # 使用新資訊為高優先級，並在分析結束後進行一致性校驗
    python src/main.py --file novel.txt --range 0-100k --chunk_size 5k --no_context --high_priority incremental
    ```
3. **恢復分析**:
    ```bash
    python src/main.py --file novel.txt
    ```
