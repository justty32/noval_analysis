import json
import os
import datetime
from utils import log_info, log_warn, log_error

class KnowledgeManager:
    def __init__(self, analyzer, log_dir="data/logs"):
        self.analyzer = analyzer
        self.log_dir = log_dir
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)

    def _log_llm_call(self, task_name, response):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        log_file = os.path.join(self.log_dir, f"{timestamp}_{task_name}.json")
        log_data = {
            "timestamp": timestamp,
            "task": task_name,
            "response": response
        }
        try:
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            log_error(f"日誌寫入失敗: {e}")

    def compress_knowledge(self, current_knowledge, compress_prompt_template, current_threshold, max_cycles=3, fallback_threshold=500, is_token_based=False):
        """多次壓縮背景知識，直到低於閾值或達到最大次數。"""
        unit = "Tokens" if is_token_based else "字元"
        log_info(f"正在進行知識壓縮 (閾值: {current_threshold} {unit}, 最大次數: {max_cycles})...")
        cycles = 0
        knowledge = current_knowledge
        
        def get_current_len(text):
            return self.analyzer.calculate_tokens(text) if is_token_based else len(text)

        while get_current_len(knowledge) > current_threshold and cycles < max_cycles:
            cycles += 1
            log_info(f"  壓縮週期 {cycles}/{max_cycles} (目前: {get_current_len(knowledge)} {unit})...")
            prompt = compress_prompt_template.replace("{current_knowledge}", knowledge)
            
            response = self.analyzer.analyze_chapter_raw(prompt)
            self._log_llm_call("compress", response)
            knowledge = response
            
            if get_current_len(knowledge) <= current_threshold:
                log_info(f"  壓縮成功，知識長度: {get_current_len(knowledge)} {unit}")
                break

        if get_current_len(knowledge) > current_threshold:
            log_warn(f"經過 {max_cycles} 次壓縮後，知識長度 ({get_current_len(knowledge)} {unit}) 仍大於閾值 ({current_threshold})。")
            log_warn(f"  將截斷多餘內容。")
            knowledge = knowledge[:fallback_threshold]
        
        return knowledge

    def get_incremental_update(self, prompt_template, chunk_content, output_format, incremental_instruction="", current_knowledge=None):
        """獲取本章節的新增或變更內容 (current_knowledge 為可選)。"""
        final_prompt = prompt_template.replace("{chapter_content}", chunk_content)
        
        # 若提供背景知識且模板包含對應佔位符，則進行替換
        if current_knowledge is not None:
            final_prompt = final_prompt.replace("{current_knowledge}", str(current_knowledge))
        else:
            # 若不提供背景知識，則將佔位符替換為空字串或移除相關區塊
            final_prompt = final_prompt.replace("{current_knowledge}", "(無提供背景知識，請專注於提取當前文本)")
        
        full_parts = [final_prompt, incremental_instruction, output_format]
        final_prompt = "\n\n".join([p for p in full_parts if p.strip()])
        
        response = self.analyzer.analyze_chapter_raw(final_prompt, task_type="extraction")
        self._log_llm_call("extract_increment", response)
        return response

    def smart_merge(self, current_data, incremental_json, merge_prompt_template, high_priority="incremental"):
        """
        使用 LLM 智能合併新舊知識庫。
        high_priority: 'current' 或 'incremental'，決定哪方的資料優先級更高。
        """
        priority_desc = "新提取的內容 (Incremental)" if high_priority == "incremental" else "現有的主知識庫 (Current)"
        log_info(f"正在進行 LLM 智能合併 (高優先級: {priority_desc})...")
        
        prompt = merge_prompt_template.replace("{current_data}", json.dumps(current_data, ensure_ascii=False))
        prompt = prompt.replace("{incremental_json}", json.dumps(incremental_json, ensure_ascii=False))
        
        system_prompt = (
            f"你是一位數據管理專家。當前合併任務中，優先級較高的是：{priority_desc}。 "
            "若兩者資訊發生邏輯衝突，請以高優先級方的描述為準。請確保 JSON 結構正確且完整。"
        )
        
        response = self.analyzer.analyze_chapter_raw(prompt, system_prompt=system_prompt, task_type="merge")
        self._log_llm_call("smart_merge", response)
        return response

    def validate_consistency(self, current_data, validate_prompt_template):
        """校驗知識庫內容的一致性。"""
        log_info("正在進行知識一致性校驗...")
        prompt = validate_prompt_template.replace("{current_data}", json.dumps(current_data, ensure_ascii=False))
        
        response = self.analyzer.analyze_chapter_raw(prompt, task_type="validation")
        self._log_llm_call("validate_consistency", response)
        return response

    def repair_knowledge(self, current_data, conflicts, repair_prompt_template):
        """根據衝突資訊修復知識庫。"""
        log_info("正在根據校驗結果修復知識庫...")
        prompt = repair_prompt_template.replace("{current_data}", json.dumps(current_data, ensure_ascii=False))
        prompt = prompt.replace("{conflicts}", conflicts)
        
        response = self.analyzer.analyze_chapter_raw(prompt, task_type="validation")
        self._log_llm_call("repair_knowledge", response)
        return response
