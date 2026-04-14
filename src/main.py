import os
import yaml
import argparse
import json
import importlib.util
from analyzer import NovelAnalyzer
from storage import NovelStorage

def load_summarizer(file_path):
    spec = importlib.util.spec_from_file_location("summarizer_module", file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def parse_size(size_str):
    if size_str is None:
        return None
    size_str = size_str.lower().strip()
    if size_str.endswith('k'):
        return int(float(size_str[:-1]) * 1000)
    if size_str.endswith('m'):
        return int(float(size_str[:-1]) * 1000000)
    return int(size_str)

def main():
    parser = argparse.ArgumentParser(description="小說分析器 - 單一檔案靈活切片工具")
    parser.add_argument("--file", type=str, help="小說主檔案 (.txt)", required=True)
    parser.add_argument("--range", type=str, help="分析字元範圍, 例如: 0-10k, 10k-20k", default="0-10k")
    parser.add_argument("--chunk_size", type=str, help="每一批處理的字數 (若 range 內含多個 chunk), 例如: 5k", default="5k")
    parser.add_argument("--encoding", type=str, help="檔案編碼", default="utf-8")
    parser.add_argument("--config", type=str, help="設定檔路徑", default="configs/settings.yaml")
    parser.add_argument("--prompt_file", type=str, help="Prompt 範本路徑", default="configs/prompts.yaml")
    parser.add_argument("--prompt", type=str, help="要使用的 Prompt 名稱 (YAML 中的 key)", default="analysis_prompt")
    parser.add_argument("--context", type=str, help="額外注入的背景知識檔案 (JSON)", default=None)
    parser.add_argument("--output", type=str, help="輸出檔案名稱", default="novel_settings.json")
    parser.add_argument("--summarizer", type=str, help="摘要模組路徑 (.py)", default="src/summarizers/default.py")
    
    args = parser.parse_args()

    # 載入設定、Prompt 以及 摘要模組
    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    with open(args.prompt_file, "r", encoding="utf-8") as f:
        prompts = yaml.safe_load(f)

    summarizer_mod = load_summarizer(args.summarizer)
    analyzer = NovelAnalyzer(config, prompts)
    
    # 載入 Context
    initial_data = {}
    if args.context and os.path.exists(args.context):
        with open(args.context, "r", encoding="utf-8") as f:
            initial_data = json.load(f)
        print(f"已載入外部 Context: {args.context}")
    storage = NovelStorage(data=initial_data)

    # 解析範圍與切片步長
    parts = args.range.split("-")
    start_pos = parse_size(parts[0])
    end_pos = parse_size(parts[1]) if len(parts) > 1 else None
    step = parse_size(args.chunk_size)

    # --- 效能優化：不一次讀取全檔案 ---
    file_size = os.path.getsize(args.file)
    print(f"正在分析檔案: {args.file}")
    
    current_ptr = start_pos
    processed_dir = "data/processed"

    # 使用 open 緩慢讀取指定段落
    with open(args.file, "r", encoding=args.encoding) as f:
        # 跳到開始位置 (注意: 字元偏移量在不同編碼下可能不準確，但在 UTF-8 下 seek 是字節偏移，read(n) 是字元)
        # 為了準確，我們讀取全文但僅在 current_ptr 時開始處理，或者使用更精確的逐行讀取
        # 這裡採用分段 read 的方式來節省記憶體
        f.seek(0)
        # 如果 start_pos 很大，我們需要先跳過前面的內容
        remaining_to_skip = start_pos
        while remaining_to_skip > 0:
            f.read(min(remaining_to_skip, 1024*1024)) # 每次跳過 1MB
            remaining_to_skip -= 1024*1024
            if remaining_to_skip < 0: break

        while (end_pos is None or current_ptr < end_pos):
            read_len = step
            if end_pos:
                read_len = min(step, end_pos - current_ptr)
            
            chunk_content = f.read(read_len)
            if not chunk_content: # 檔案結束
                break
                
            next_ptr = current_ptr + len(chunk_content)
            print(f"\n--- 正在分析範圍: {current_ptr} 到 {next_ptr} ---")
            
            # 動態產生 Context
            summary_template = prompts.get('summary_template', '{raw_json}')
            current_knowledge = summarizer_mod.summarize(storage.data, summary_template)
            
            # 取得輸出格式要求
            output_format = getattr(summarizer_mod, 'get_output_format', lambda: "")()
            
            # 從 YAML 中獲取 Prompt 範本
            prompt_template = prompts.get(args.prompt, '{current_knowledge}\n{chapter_content}')
            
            # --- 修復 1：使用手動 replace 避免與 output_format 中的大括號衝突 ---
            final_prompt = prompt_template.replace("{current_knowledge}", str(current_knowledge))
            final_prompt = final_prompt.replace("{chapter_content}", chunk_content)
            
            # 最後附加輸出格式要求 (此部分不再進行 format)
            final_prompt = f"{final_prompt}\n\n{output_format}"
            
            # 調用分析
            result_text = analyzer.analyze_chapter_raw(final_prompt)
            
            # 嘗試解析 JSON
            try:
                start = result_text.find("{")
                end = result_text.rfind("}") + 1
                if start != -1 and end != -1:
                    result_json = json.loads(result_text[start:end])
                    storage.update(result_json)
                    storage.save(processed_dir, filename=args.output)
                    print(f"成功更新並儲存知識庫。")
                else:
                    print(f"警告: 此區段返回格式非 JSON。")
            except Exception as e:
                print(f"錯誤: 解析 JSON 時發生異常: {e}")

            current_ptr = next_ptr
            if end_pos and current_ptr >= end_pos:
                break

    print(f"\n分析任務完成。結果儲存於: {os.path.join(processed_dir, args.output)}")

if __name__ == "__main__":
    main()
