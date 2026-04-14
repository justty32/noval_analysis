# 小說分析器 (Novel Analysis)

這是一個強大的 Python 應用程式，專為處理超大型單一 `.txt` 小說設計。它透過 LLM 自動化分析世界觀、勢力、人物與事件，並支援迭代式掃描，徹底解決上下文窗口限制的問題。

## 核心功能
- **單一大型檔案切片**: 透過字元偏移量 (Character Offset) 指定分析範圍，支援 `10k`, `1m` 等單位。
- **LiteLLM 整合**: 一套代碼串接所有主流 LLM API，包括 Gemini, GPT-4, Claude 等。
- **動態背景注入**: 分析每一區段時，自動將之前的分析結果作為背景背景注入 Prompt。
- **插件化摘要模組**: 自由切換分析目標（如專注於人物關係、或粗略掃描勢力），並由插件動態定義輸出 JSON 格式。

## 專案架構
```text
novel_analysis/
├── configs/            # 存放模型設定 (settings.yaml) 與 Prompt 範本 (prompts.yaml)
├── data/               # 資料夾
│   └── processed/      # 存放已分析的結構化 JSON 資料
├── src/                # 核心代碼
│   ├── main.py         # 執行入口，處理切片、讀取檔案與管理工作流
│   ├── analyzer.py     # 調用 LiteLLM
│   ├── storage.py      # 更新與儲存知識庫
│   └── summarizers/    # 摘要插件模組 (負責產生背景背景與輸出格式要求)
├── requirements.txt    # 依賴清單 (litellm, pyyaml)
├── GEMINI.md           # 開發上下文參考 (繁體中文)
└── readme.md           # 本說明文件
```

## 快速開始
1. **安裝環境**: `pip install litellm pyyaml`
2. **設定 API KEY**: 設定系統環境變數，例如 `export GEMINI_API_KEY="your_key_here"`。
3. **執行分析**:
    ```bash
    # 分析第 0 到 1 萬字，每 5 千字為一個單位
    python src/main.py --file your_novel.txt --range 0-10k --chunk_size 5k
    ```

## 參數說明
- `--file`: 小說 `.txt` 檔案路徑。
- `--range`: 分析範圍，例如 `100k-200k`。
- `--chunk_size`: 單次分析的字數規模。
- `--summarizer`: 指定摘要插件，如 `src/summarizers/character_only.py`。
- `--encoding`: 檔案編碼 (預設為 `utf-8`)。

## 開發進度
- [x] 單一檔案支援與字元切片
- [x] LiteLLM 整合與環境變數安全設計
- [x] 插件化摘要系統 (Summarizers)
- [x] 指定輸出 JSON 格式動態注入
- [ ] 複雜數據合併與去重演算法 (優化中)
