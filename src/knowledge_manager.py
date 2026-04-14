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

    def compress_knowledge(self, current_knowledge, compress_prompt_template, current_threshold, max_cycles=3, fallback_threshold=500):
        """
        多次壓縮背景知識，直到低於閾值或達到最大次數。
        若超過最大次數仍大於閾值，則截斷並降低閾值。
        """
        print(f"正在進行知識壓縮 (閾值: {current_threshold}, 最大次數: {max_cycles})...")
        cycles = 0
        knowledge = current_knowledge
        
        while len(knowledge) > current_threshold and cycles < max_cycles:
            cycles += 1
            print(f"  壓縮週期 {cycles}/{max_cycles}...")
            prompt = compress_prompt_template.replace("{current_knowledge}", knowledge)
            
            response = self.analyzer.analyze_chapter_raw(prompt)
            self._log_llm_call("compress", prompt, response)
            knowledge = response
            
            if len(knowledge) <= current_threshold:
                print(f"  壓縮成功，知識長度: {len(knowledge)}")
                break

        if len(knowledge) > current_threshold:
            print(f"警告: 經過 {max_cycles} 次壓縮後，知識長度 ({len(knowledge)}) 仍大於閾值 ({current_threshold})。")
            print(f"  將截斷多餘內容，並將後續閾值設為 {fallback_threshold}。")
            # 截斷並設定新的、更低的閾值
            knowledge = knowledge[:fallback_threshold]
            # 注意：這裡不直接修改 class 中的 threshold，而是返回知識
            # 實際 threshold 的改變應該由 caller 處理，或在此處返回一個標誌
            # 為了簡單起見，這裡直接傳回截斷後的知識
        
        return knowledge

    def get_incremental_update(self, prompt_template, current_knowledge, chunk_content, output_format, incremental_instruction=""):
        """
        獲取本章節的新增或變更內容 (Incremental Update)。
        """
        final_prompt = prompt_template.replace("{current_knowledge}", str(current_knowledge))
        final_prompt = final_prompt.replace("{chapter_content}", chunk_content)
        
        # 組合最終 Prompt
        full_parts = [final_prompt, incremental_instruction, output_format]
        final_prompt = "\n\n".join([p for p in full_parts if p.strip()])
        
        response = self.analyzer.analyze_chapter_raw(final_prompt)
        self._log_llm_call("extract_increment", final_prompt, response)
        return response

    def smart_merge(self, current_data, incremental_json, merge_prompt_template):
        """
        使用 LLM 智能合併新舊知識庫。
        """
        print("正在進行 LLM 智能合併...")
        prompt = merge_prompt_template.replace("{current_data}", json.dumps(current_data, ensure_ascii=False))
        prompt = prompt.replace("{incremental_json}", json.dumps(incremental_json, ensure_ascii=False))
        
        response = self.analyzer.analyze_chapter_raw(prompt)
        self._log_llm_call("smart_merge", prompt, response)
        return response
