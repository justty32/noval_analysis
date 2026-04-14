import os
import yaml
import argparse
import json
import importlib.util
import re
from analyzer import NovelAnalyzer
from storage import NovelStorage
from knowledge_manager import KnowledgeManager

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

def extract_json(text):
    """
    強大的 JSON 提取與修復工具。
    """
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start == -1 or end == 0:
            return None
        
        json_str = text[start:end]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            open_braces = json_str.count('{')
            close_braces = json_str.count('}')
            open_brackets = json_str.count('[')
            close_brackets = json_str.count(']')
            
            fixed_json = json_str
            if open_brackets > close_brackets:
                fixed_json += "]" * (open_brackets - close_brackets)
            if open_braces > close_braces:
                fixed_json += "}" * (open_braces - close_braces)
            
            try:
                return json.loads(fixed_json)
            except:
                fixed_json = re.sub(r',\s*([\]}])', r'\1', fixed_json)
                return json.loads(fixed_json)
    except Exception as e:
        print(f"JSON 提取失敗: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="小說分析器 - 模組化強化版")
    parser.add_argument("--file", type=str, help="小說主檔案 (.txt)", required=True)
    parser.add_argument("--range", type=str, help="分析範圍, 例如: 0-10k", default="0-10k")
    parser.add_argument("--chunk_size", type=str, help="處理單位, 例如: 5k", default="5k")
    parser.add_argument("--encoding", type=str, help="檔案編碼", default="utf-8")
    parser.add_argument("--config", type=str, help="設定檔路徑", default="configs/settings.yaml")
    parser.add_argument("--prompt_file", type=str, help="Prompt 範本路徑", default="configs/prompts.yaml")
    parser.add_argument("--prompt", type=str, help="Prompt 名稱", default="analysis_prompt")
    parser.add_argument("--context", type=str, help="Context JSON 路徑", default=None)
    parser.add_argument("--output", type=str, help="輸出檔案名稱", default="novel_knowledge.json")
    parser.add_argument("--summarizer", type=str, help="摘要模組路徑", default="src/summarizers/default.py")
    
    args = parser.parse_args()

    # 1. 初始化
    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    with open(args.prompt_file, "r", encoding="utf-8") as f:
        prompts = yaml.safe_load(f)
    summarizer_mod = load_summarizer(args.summarizer)
    
    analyzer = NovelAnalyzer(config, prompts)
    km = KnowledgeManager(analyzer)
    
    initial_data = {}
    if args.context and os.path.exists(args.context):
        with open(args.context, "r", encoding="utf-8") as f:
            initial_data = json.load(f)
        print(f"已載入 Context: {args.context}")
    storage = NovelStorage(data=initial_data)

    parts = args.range.split("-")
    start_pos = parse_size(parts[0])
    end_pos = parse_size(parts[1]) if len(parts) > 1 else None
    step = parse_size(args.chunk_size)
    processed_dir = "data/processed"

    # 2. 開始分析流程
    current_ptr = start_pos
    with open(args.file, "r", encoding=args.encoding) as f:
        f.seek(0)
        remaining_to_skip = start_pos
        while remaining_to_skip > 0:
            f.read(min(remaining_to_skip, 1024*1024))
            remaining_to_skip -= 1024*1024

        while (end_pos is None or current_ptr < end_pos):
            read_len = min(step, (end_pos - current_ptr) if end_pos else step)
            chunk_content = f.read(read_len)
            if not chunk_content: break
            
            next_ptr = current_ptr + len(chunk_content)
            print(f"\n--- 分析區段: {current_ptr}  {next_ptr} ---")
            
            # A. 取得目前知識背景
            summary_template = prompts.get('summary_template', '{raw_json}')
            current_knowledge = summarizer_mod.summarize(storage.data, summary_template)
            
            # B. 檢測知識摘要是否過長，若是則精簡
            if len(current_knowledge) > 5000:
                current_knowledge = km.compress_knowledge(current_knowledge)
            
            # C. 獲取增量更新 (LLM Step 1)
            output_format = getattr(summarizer_mod, 'get_output_format', lambda: "")()
            prompt_template = prompts.get(args.prompt, '{current_knowledge}\n{chapter_content}')
            
            incremental_text = km.get_incremental_update(prompt_template, current_knowledge, chunk_content, output_format)
            incremental_json = extract_json(incremental_text)
            
            if incremental_json:
                # D. 智能合併 (LLM Step 2)
                merged_text = km.smart_merge(storage.data, incremental_json)
                merged_json = extract_json(merged_text)
                
                if merged_json:
                    storage.data = merged_json
                    # 版本留檔與儲存
                    ver_filename = args.output.replace(".json", f"_{next_ptr}.json")
                    storage.save(processed_dir, filename=ver_filename)
                    storage.save(processed_dir, filename=args.output)
                    print(f"成功更新主知識庫並留檔。")
                else:
                    print("警告: 智能合併失敗，回退至普通合併。")
                    storage.update(incremental_json)
                    storage.save(processed_dir, filename=args.output)
            else:
                print("警告: 該區段未獲取到增量 JSON。")

            current_ptr = next_ptr

    print(f"\n分析任務完成。結果路徑: {os.path.join(processed_dir, args.output)}")

if __name__ == "__main__":
    main()
