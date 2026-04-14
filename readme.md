# 小說分析器 (Novel Analysis)

專為處理超大型單一 `.txt` 小說設計，透過 LLM 自動化分析與迭代更新知識庫。

## 核心功能
- **流式讀取與切片**: 透過字元偏移量處理數十萬至數百萬字的小說。
- **漸進式知識庫更新**: 包含背景壓縮、增量提取與智能合併。
- **全記錄日誌**: 所有與 LLM 的通訊都會記錄在 `data/logs/` 下。
- **跨平台模型支援**: 支援 Google Gemini API 與本地 Ollama (如 Qwen2.5/Qwen3)。

## 專案結構
```text
novel_analysis/
├── configs/            # 模型參數與 Prompt 範本
├── data/               # 資料夾 (被 .gitignore)
│   ├── processed/      # 存放已分析的 JSON 知識庫
│   └── logs/           # 存放 LLM 原始呼叫日誌 (新功能)
├── src/                # 核心代碼
│   ├── main.py         # 執行入口
│   ├── analyzer.py     # API 通訊
│   ├── knowledge_manager.py # 知識壓縮、增量與合併 (核心邏輯)
│   ├── storage.py      # 更新、合併與儲存 (IO)
│   └── summarizers/    # 摘要插件
└── requirements.txt    # 依賴清單
```

## 快速開始
1. **安裝依賴**: `pip install requests pyyaml`
2. **本地 Ollama 設定**:
    在 `configs/settings.yaml` 中設定 `ollama_url: "http://localhost:11434/api/chat"` 與 `model_name`。
3. **執行分析**:
    ```bash
    python src/main.py --file your_novel.txt --range 0-50k
    ```
