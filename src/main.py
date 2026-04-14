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
    """
    將 1k, 2k, 1m 等字串轉換為整數。
    """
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
    parser.add_argument("--context", type=str, help="額外注入的背景知識檔案 (JSON)", default=None)
    parser.add_argument("--output", type=str, help="輸出檔案名稱", default="novel_settings.json")
    parser.add_argument("--summarizer", type=str, help="摘要模組路徑 (.py)", default="src/summarizers/default.py")
    
    args = parser.parse_args()

    # 載入設定與模組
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

    # 解析範圍
    parts = args.range.split("-")
    start_pos = parse_size(parts[0])
    end_pos = parse_size(parts[1]) if len(parts) > 1 else None
    step = parse_size(args.chunk_size)

    # 讀取檔案內容
    print(f"正在讀取檔案: {args.file} (編碼: {args.encoding})")
    with open(args.file, "r", encoding=args.encoding) as f:
        full_text = f.read()
    
    total_len = len(full_text)
    end_pos = min(end_pos, total_len) if end_pos else total_len
    
    print(f"檔案總字數: {total_len}, 預計分析範圍: {start_pos} 到 {end_pos}")

    current_ptr = start_pos
    processed_dir = "data/processed"

    while current_ptr < end_pos:
        next_ptr = min(current_ptr + step, end_pos)
        print(f"\n--- 正在分析範圍: {current_ptr} 到 {next_ptr} ---")
        
        chunk_content = full_text[current_ptr:next_ptr]
        
        # 動態產生 Context
        summary_template = prompts.get('summary_template', '{raw_json}')
        current_knowledge = summarizer_mod.summarize(storage.data, summary_template)
        
        # 取得摘要模組建議的輸出格式並附加至 Prompt
        output_format = getattr(summarizer_mod, 'get_output_format', lambda: "")()
        
        # 從 YAML 中根據 --prompt 參數選取指定的 Prompt 範本
        full_prompt_template = prompts.get(args.prompt, '{current_knowledge}\n{chapter_content}')
        full_prompt = f"{full_prompt_template}\n\n{output_format}"
        
        # 填充變數
        final_prompt = full_prompt.format(
            current_knowledge=current_knowledge,
            chapter_content=chunk_content
        )
        
        # 調用分析
        result_text = analyzer.analyze_chapter_raw(final_prompt)
        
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
            print(f"錯誤: 解析此區段時發生異常: {e}")

        current_ptr = next_ptr

    print(f"\n分析任務完成。最終結果儲存於: {os.path.join(processed_dir, args.output)}")

if __name__ == "__main__":
    main()
)}")

if __name__ == "__main__":
    main()
