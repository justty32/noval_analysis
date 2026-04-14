# 小說分析器 (Novel Analysis)

專為處理超大型單一 `.txt` 小說設計，透過 LLM 自動化分析與迭代更新知識庫。

## 核心功能
- **流式讀取與切片**: 透過字元偏移量處理數十萬至數百萬字的小說。
- **漸進式知識庫更新**: 包含背景壓縮、增量提取與智能合併。
- **穩定的 JSON 處理**: 支援損壞 JSON 的自動修復與穩定格式化 (Safe Formatting)。
- **全記錄日誌**: 所有與 LLM 的通訊都會記錄在 `data/logs/` 下。
- **跨平台模型支援**: 支援 Google Gemini API 與本地 Ollama (如 Gemma 3, Qwen 2.5)。

## 專案結構
```text
novel_analysis/
├── configs/            # 模型參數與 Prompt 範本
├── data/               # 資料夾 (被 .gitignore)
│   ├── processed/      # 存放已分析的 JSON 知識庫
│   └── logs/           # 存放 LLM 原始呼叫日誌
├── src/                # 核心代碼
│   ├── main.py         # 執行入口 (參數解析)
│   ├── processor.py    # 核心分析引擎 (切片調度)
│   ├── analyzer.py     # API 通訊
│   ├── knowledge_manager.py # 知識管理 (核心邏輯)
│   ├── storage.py      # 更新、合併與儲存 (IO)
│   ├── utils.py        # 通用輔助工具
│   └── summarizers/    # 摘要插件
└── requirements.txt    # 依賴清單
```

## 最近更新 (2026.04.14)
- **核心架構重構**: 完成模組化抽離，提高維護性。
- **穩定性修復**: 解決了 `KnowledgeManager` 多行字串語法錯誤、檔案位移偏差等關鍵 Bug。
- **Ollama 優化**: 預設設定已適配本地 Ollama 模型 (Gemma 3)，實測通過。

## 快速開始
1. **安裝依賴**: `pip install requests pyyaml`
2. **本地 Ollama 設定**:
    在 `configs/settings.yaml` 中確認 `ollama_url` 設為 `http://localhost:11434/api/chat`。
3. **執行分析**:
    ```bash
    # 範例：分析琥珀之劍前 2000 字，每 5000 字為一個處理單位
    python src/main.py --file data/raw/琥珀之劍.txt --range 0-2k --chunk_size 5k
    ```
