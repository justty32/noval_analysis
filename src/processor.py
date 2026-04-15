import os
import json
from utils import extract_json, log_info, log_warn, log_error, atomic_save_json

class NovelProcessor:
    def __init__(self, analyzer, km, storage, summarizer_mod, config, prompts):
        self.analyzer = analyzer
        self.km = km
        self.storage = storage
        self.summarizer_mod = summarizer_mod
        self.config = config
        self.prompts = prompts
        self.processed_dir = "data/processed"
        self.state_file = os.path.join(self.processed_dir, "novel_state.json")

    def save_state(self, current_ptr, file_path, output_filename):
        """儲存當前分析狀態。"""
        state = {
            "current_ptr": current_ptr,
            "file_path": file_path,
            "output_filename": output_filename,
            "timestamp": str(os.path.getmtime(file_path))
        }
        atomic_save_json(state, self.state_file)

    def load_state(self):
        """讀取分析狀態。"""
        if os.path.exists(self.state_file):
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def process_file(self, file_path, start_pos, end_pos, step, encoding, output_filename, prompt_key, compress_key, merge_key, inc_key):
        # 0. 檢查斷點恢復
        state = self.load_state()
        if state and state.get("file_path") == file_path:
            if start_pos == 0 and state.get("current_ptr", 0) > 0:
                log_info(f"偵測到斷點，將從偏移量 {state['current_ptr']} 繼續分析。")
                start_pos = state["current_ptr"]

        # 1. 取得 Template
        merge_tpl = self.prompts.get(merge_key, "")
        inc_instr = self.prompts.get(inc_key, "")
        validate_tpl = self.prompts.get("consistency_check", "")
        repair_tpl = self.prompts.get("repair_knowledge", "")
        
        current_ptr = start_pos
        file_size = os.path.getsize(file_path)
        actual_end = end_pos if end_pos else file_size
        total_work = actual_end - start_pos
        
        chunk_count = 0

        with open(file_path, "r", encoding=encoding) as f:
            f.seek(0)
            rem = start_pos
            while rem > 0:
                chunk = f.read(min(rem, 1024*1024))
                if not chunk: break
                rem -= len(chunk)

            while (end_pos is None or current_ptr < end_pos):
                read_len = min(step, (end_pos - current_ptr) if end_pos else step)
                chunk_content = f.read(read_len)
                if not chunk_content: break
                
                # 智慧切片邏輯
                end_marks = ['\n', '。', '！', '？', '!', '?', '；']
                if chunk_content[-1] not in end_marks:
                    lookahead_limit = int(step * 0.3)
                    lookahead = f.read(lookahead_limit)
                    if lookahead:
                        first_mark_pos = -1
                        for i, char in enumerate(lookahead):
                            if char in end_marks:
                                first_mark_pos = i
                                break
                        if first_mark_pos != -1:
                            extra = lookahead[:first_mark_pos + 1]
                            chunk_content += extra
                            f.seek(f.tell() - (len(lookahead) - len(extra)))
                        else:
                            f.seek(f.tell() - len(lookahead))
                
                next_ptr = current_ptr + len(chunk_content)
                chunk_count += 1
                progress = ((current_ptr - start_pos) / total_work * 100) if total_work > 0 else 100.0
                log_info(f"分析中: {progress:6.2f}% | 區塊: #{chunk_count} | 偏移量: {current_ptr} -> {next_ptr}")
                
                # A. 取得與壓縮背景知識 (可選)
                current_knowledge = None
                if self.config.get("include_context_in_analysis", False):
                    current_knowledge = self.summarizer_mod.summarize(self.storage.data, self.prompts.get('summary_template', '{raw_json}'))
                    token_threshold = self.config.get("token_threshold", 3000)
                    current_tokens = self.analyzer.calculate_tokens(current_knowledge)
                    
                    if current_tokens > token_threshold:
                        current_knowledge = self.km.compress_knowledge(
                            current_knowledge, self.prompts.get(compress_key, "{current_knowledge}"), 
                            token_threshold, 
                            self.config.get("max_compression_cycles", 3),
                            self.config.get("compression_fallback_threshold", 500),
                            is_token_based=True
                        )

                # B. 獲取增量更新
                output_format = getattr(self.summarizer_mod, 'get_output_format', lambda: "")()
                prompt_template = self.prompts.get(prompt_key, self.prompts.get("epic_analysis", ""))
                
                incremental_text = self.km.get_incremental_update(
                    prompt_template, chunk_content, output_format, inc_instr, 
                    current_knowledge=current_knowledge
                )
                incremental_json = extract_json(incremental_text)
                
                # B. 合併 (預設增量內容為高優先級)
                if incremental_json:
                    high_priority = self.config.get("high_priority", "incremental")
                    merged_text = self.km.smart_merge(self.storage.data, incremental_json, merge_tpl, high_priority=high_priority)
                    merged_json = extract_json(merged_text)
                    if merged_json:
                        self.storage.data = merged_json
                    else:
                        log_warn("智慧合併失敗，使用回退模式。")
                        self.storage.update(incremental_json)
                    
                    # C. 儲存
                    ver_filename = output_filename.replace(".json", f"_{next_ptr}.json")
                    self.storage.save(self.processed_dir, filename=ver_filename)
                    self.storage.save(self.processed_dir, filename=output_filename)
                    self.save_state(next_ptr, file_path, output_filename)
                else:
                    log_warn(f"區段 {current_ptr}-{next_ptr} 未獲取到有效更新。")

                current_ptr = next_ptr
        
        # D. 最終校驗 (從迴圈中移出)
        if validate_tpl:
            log_info("進入最終一致性校驗階段...")
            check_res = self.km.validate_consistency(self.storage.data, validate_tpl)
            if "矛盾" in check_res or "衝突" in check_res:
                log_warn("偵測到知識庫不一致，嘗試修復...")
                repaired_text = self.km.repair_knowledge(self.storage.data, check_res, repair_tpl)
                repaired_json = extract_json(repaired_text)
                if repaired_json:
                    self.storage.data = repaired_json
                    self.storage.save(self.processed_dir, filename=output_filename)
                    log_info("知識庫終期修復完成。")
            else:
                log_info("最終校驗通過，未發現明顯矛盾。")

        # 最終報告
        log_info("=" * 30)
        log_info(f"分析完成！總計消耗：")
        log_info(f"  - Input Tokens:  {self.analyzer.total_input_tokens}")
        log_info(f"  - Output Tokens: {self.analyzer.total_output_tokens}")
        log_info(f"  - 總計 Tokens:   {self.analyzer.total_input_tokens + self.analyzer.total_output_tokens}")
        log_info("=" * 30)
        
        if os.path.exists(self.state_file):
            os.remove(self.state_file)
