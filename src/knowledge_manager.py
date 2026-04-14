import json
import os
import datetime

class KnowledgeManager:
    def __init__(self, analyzer, log_dir="data/logs"):
        self.analyzer = analyzer
        self.log_dir = log_dir
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)

    def _log_llm_call(self, task_name, prompt, response):
        """
        記錄 LLM 的原始輸入與輸出。
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        log_file = os.path.join(self.log_dir, f"{timestamp}_{task_name}.json")
        log_data = {
            "timestamp": timestamp,
            "task": task_name,
            "prompt": prompt,
            "response": response
        }
        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)

    def compress_knowledge(self, current_knowledge, compress_prompt_template):
        """
        當背景知識過長時進行精簡。
        """
        print("檢測到知識摘要過長，正在進行精簡...")
        # 替換範本變數
        prompt = compress_prompt_template.replace("{current_knowledge}", current_knowledge)
        
        response = self.analyzer.analyze_chapter_raw(prompt)
        self._log_llm_call("compress", prompt, response)
        return response

    def get_incremental_update(self, prompt_template, current_knowledge, chunk_content, output_format, incremental_instruction=""):
        """
        獲取本章節的新增或變更內容 (Incremental Update)。
        """
        final_prompt = prompt_template.replace("{current_knowledge}", str(current_knowledge))
        final_prompt = final_prompt.replace("{chapter_content}", chunk_content)
        
        # 組合增量指令與輸出格式
        final_prompt = f"{final_prompt}\n{incremental_instruction}\n\n{output_format}"
        
        response = self.analyzer.analyze_chapter_raw(final_prompt)
        self._log_llm_call("extract_increment", final_prompt, response)
        return response

    def smart_merge(self, current_data, incremental_json, merge_prompt_template):
        """
        使用 LLM 智能合併新舊知識庫。
        """
        print("正在進行 LLM 智能合併...")
        # 替換範本變數
        prompt = merge_prompt_template.replace("{current_data}", json.dumps(current_data, ensure_ascii=False))
        prompt = prompt.replace("{incremental_json}", json.dumps(incremental_json, ensure_ascii=False))
        
        response = self.analyzer.analyze_chapter_raw(prompt)
        self._log_llm_call("smart_merge", prompt, response)
        return response
