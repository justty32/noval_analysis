# 小說分析器 (Novel Analysis)

專為處理超大型單一 `.txt` 小說設計，透過 LLM 自動化分析、智慧合併與一致性校驗維護精確知識庫。

## 核心功能
- **智慧語義切片**: 透過「語義感知邊界偵測」自動尋找句末標點或換行，避免語意斷裂。
- **Token 管理系統**: 基於 Token 數量的精確壓縮與統計，確保不超出模型 Context 限制。
- **多模型路由協作**: 支持任務分層（快模型提取 + 好模型合併/校驗），兼顧成本與品質。
- **知識一致性維護**: 定期校驗並修復知識庫中的邏輯衝突。
- **穩定的 JSON 與儲存**: 具備「深度修復」JSON 解析與「原子寫入」機制，防範資料損毀。
- **中斷恢復機制**: 自動記錄分析狀態 (Checkpointing)，重啟後可從上次中斷處恢復。

## 專案結構
```text
novel_analysis/
├── configs/            # 模型參數、路由與 Prompt 範本
├── data/               # 資料夾 (被 .gitignore)
│   ├── processed/      # 存放已分析 JSON、備份與狀態檔
│   └── logs/           # 存放 LLM 原始呼叫日誌
├── src/                # 核心代碼
│   ├── main.py         # 執行入口
│   ├── processor.py    # 分析引擎 (智慧切片、斷點控制)
│   ├── analyzer.py     # 通訊封裝 (LiteLLM, 模型路由, Token 追蹤)
│   ├── knowledge_manager.py # 知識管理 (增量、合併、校驗)
│   ├── storage.py      # 資料安全存儲
│   ├── utils.py        # 通用工具 (JSON 修復, 原子寫入)
│   └── summarizers/    # 摘要插件
└── requirements.txt    # 依賴清單 (litellm, pyyaml)
```

## 最近更新 (2026.04.15)
- **核心架構優化**: 導入 `litellm` 全面支援重試機制與多模型分層。
- **穩定性修復**: 強化 JSON 解析以應對常見格式錯誤，修復 Windows 檔案鎖定與除零錯誤。
- **智慧度提升**: 加入 One-shot 合併、Token 統計報告與自動化一致性校驗。

## 快速開始
1. **安裝依賴**: `pip install litellm pyyaml`
2. **模型設定**:
    在 `configs/settings.yaml` 中配置 `ollama_url` 或對應的 API 密鑰。
3. **執行分析**:
    ```bash
    # 從 0 開始分析，每 5000 字為一個智慧區段
    python src/main.py --file data/raw/novel.txt --range 0-100k --chunk_size 5k
    ```
