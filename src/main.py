import os
import yaml
import argparse
import json
from analyzer import NovelAnalyzer
from storage import NovelStorage
from knowledge_manager import KnowledgeManager
from processor import NovelProcessor
from utils import load_summarizer, parse_size

def main():
    parser = argparse.ArgumentParser(description="小說分析器 - 架構優化版")
    parser.add_argument("--file", type=str, help="小說主檔案 (.txt)", required=True)
    parser.add_argument("--range", type=str, help="分析範圍, 例如: 0-10k", default="0-10k")
    parser.add_argument("--chunk_size", type=str, help="處理單位, 例如: 5k", default="5k")
    parser.add_argument("--encoding", type=str, help="檔案編碼", default="utf-8")
    parser.add_argument("--config", type=str, help="設定檔路徑", default="configs/settings.yaml")
    parser.add_argument("--prompt_file", type=str, help="Prompt 範本路徑", default="configs/prompts.yaml")
    parser.add_argument("--prompt", type=str, help="主分析 Prompt 名稱", default="analysis_prompt")
    parser.add_argument("--compress_prompt", type=str, help="壓縮 Prompt 名稱", default="compress_knowledge")
    parser.add_argument("--merge_prompt", type=str, help="合併 Prompt 名稱", default="smart_merge")
    parser.add_argument("--inc_prompt", type=str, help="增量指令 Prompt 名稱", default="incremental_instruction")
    
    parser.add_argument("--context", type=str, help="Context JSON 路徑", default=None)
    parser.add_argument("--output", type=str, help="輸出檔案名稱", default="novel_knowledge.json")
    parser.add_argument("--summarizer", type=str, help="摘要模組路徑", default="src/summarizers/default.py")
    
    args = parser.parse_args()

    # 1. 載入配置與初始化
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

    # 2. 啟動處理器
    processor = NovelProcessor(analyzer, km, storage, summarizer_mod, config, prompts)
    
    start_pos = parse_size(args.range.split("-")[0])
    end_pos = parse_size(args.range.split("-")[1]) if "-" in args.range else None
    step = parse_size(args.chunk_size)

    processor.process_file(
        file_path=args.file,
        start_pos=start_pos,
        end_pos=end_pos,
        step=step,
        encoding=args.encoding,
        output_filename=args.output,
        prompt_key=args.prompt,
        compress_key=args.compress_prompt,
        merge_key=args.merge_prompt,
        inc_key=args.inc_prompt
    )

    print(f"\n分析完成。最終結果存於: data/processed/{args.output}")

if __name__ == "__main__":
    main()
