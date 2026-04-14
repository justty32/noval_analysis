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

    def compress_knowledge(self, current_knowledge):
        """
        當背景知識過長時進行精簡。
        """
        print("檢測到知識摘要過長，正在進行精簡...")
        prompt = f"請將以下冗長的小說背景知識摘要精簡，保留所有關鍵角色、勢力、史詩傳說與地理的核心設定。請去除重複描述，保持條目化。輸出必須是易於 LLM 理解的文本格式：\n\n{current_knowledge}"
        
        response = self.analyzer.analyze_chapter_raw(prompt)
        self._log_llm_call("compress", prompt, response)
        return response

    def get_incremental_update(self, prompt_template, current_knowledge, chunk_content, output_format):
        """
        獲取本章節的新增或變更內容 (Incremental Update)。
        """
        incremental_instruction = "\n注意：請專注於提取本段落中新出現的要素，或對已有設定的明確更新。如果某項資訊已在背景知識中且在本段落中無任何變動或補充，則不需要重複輸出。"
        
        final_prompt = prompt_template.replace("{current_knowledge}", str(current_knowledge))
        final_prompt = final_prompt.replace("{chapter_content}", chunk_content)
        final_prompt = f"{final_prompt}\n{incremental_instruction}\n\n{output_format}"
        
        response = self.analyzer.analyze_chapter_raw(final_prompt)
        self._log_llm_call("extract_increment", final_prompt, response)
        return response

    def smart_merge(self, current_data, incremental_json):
        """
        使用 LLM 智能合併新舊知識庫。
        """
        print("正在進行 LLM 智能合併...")
        merge_prompt = f"""
你是一位數據管理專家。請將以下「增量更新內容」智能地併入「現有的主知識庫」中。
規則：
1. 如果是已知人物、勢力、設定的狀態更新，請根據增量內容修正舊有條目。
2. 如果是全新要素，請加入對應列表。
3. 刪除重複、矛盾且冗長的敘述，保持各個條目精煉且準確。
4. 嚴格以 JSON 格式輸出完整更新後的所有知識內容。

[現有主知識庫]:
{json.dumps(current_data, ensure_ascii=False)}

[增量更新內容]:
{json.dumps(incremental_json, ensure_ascii=False)}
"""
        response = self.analyzer.analyze_chapter_raw(merge_prompt)
        self._log_llm_call("smart_merge", merge_prompt, response)
        return response
