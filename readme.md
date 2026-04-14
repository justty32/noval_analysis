# 小說分析器 (Novel Analysis)

這是一個強大的 Python 應用程式，專為處理超大型單一 `.txt` 小說設計。它透過 LLM 自動化分析世界觀、勢力、人物與事件，支援迭代式掃描，並採用記憶體優化的流式讀取架構。

## 核心功能
- **超大型檔案處理**: 透過字元偏移量定位，按需讀取檔案區段，不佔用大量記憶體。
- **字元範圍與單位支援**: 指定範圍如 `0-10k`, `100k-200k` 等。
- **LiteLLM 整合**: 一套代碼串接 Gemini, GPT-4, Claude 等所有主流 LLM。
- **插件化摘要系統**: 自定義背景背景呈現方式與輸出格式。
- **穩健的數據合併**: 自動更新 JSON 知識庫，支援列表數據的智能追加。

## 專案架構
```text
novel_analysis/
├── configs/            # 存放模型參數 (settings.yaml) 與 Prompt 範本 (prompts.yaml)
├── data/               # 資料夾
│   └── processed/      # 存放已分析的結構化 JSON 資料
├── src/                # 核心代碼
│   ├── main.py         # 執行入口，處理分段讀取、Prompt 組合與工作流管理
│   ├── analyzer.py     # 調用 LiteLLM (支援 raw prompt)
│   ├── storage.py      # 更新、合併與儲存知識庫 (JSON)
│   └── summarizers/    # 摘要插件模組 (定義背景與 JSON 輸出格式要求)
├── requirements.txt    # 依賴清單 (litellm, pyyaml)
├── GEMINI.md           # 開發上下文參考 (繁體中文)
└── readme.md           # 本說明文件
```

## 快速開始
1. **安裝環境**: `pip install litellm pyyaml`
2. **設定環境變數**: 設定 API KEY，例如 `export GEMINI_API_KEY="your_key_here"`。
3. **執行分析**:
    ```bash
    # 分析第 0 到 1 萬字，每 5 千字為一個處理單位
    python src/main.py --file your_novel.txt --range 0-10k --chunk_size 5k
    ```

## 參數與工作流
- `--file`: 小說 `.txt` 檔案路徑。
- `--range`: 分析範圍 (支援 `k`, `m` 縮寫)，如 `0-100k`。
- `--chunk_size`: 每次傳給 LLM 的字數區塊大小。
- `--prompt`: 指定 YAML 中的 Prompt Key，如 `--prompt rough_scan`。
- `--summarizer`: 指定摘要插件，自定義輸出的 JSON 結構。
- `--context`: 載入先前的 JSON 結果作為此次分析的背景知識。

## 開發進度
- [x] 單一大型檔案流式讀取支援
- [x] 記憶體消耗優化與性能提升
- [x] 動態 Prompt 注入與輸出格式插件化
- [x] 穩健的 JSON 解析與數據合併邏輯
- [x] LiteLLM 與環境變數安全設計
