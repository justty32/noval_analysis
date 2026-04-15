import os
import json
from utils import extract_json, log_info, log_warn, log_error

class NovelProcessor:
    def __init__(self, analyzer, km, storage, summarizer_mod, config, prompts):
        self.analyzer = analyzer
        self.km = km
        self.storage = storage
        self.summarizer_mod = summarizer_mod
        self.config = config
        self.prompts = prompts
        self.processed_dir = "data/processed"

    def process_file(self, file_path, start_pos, end_pos, step, encoding, output_filename, prompt_key, compress_key, merge_key, inc_key):
        # 1. 取得 Template
        compress_tpl = self.prompts.get(compress_key, "{current_knowledge}")
        merge_tpl = self.prompts.get(merge_key, "")
        inc_instr = self.prompts.get(inc_key, "")
        summary_template = self.prompts.get('summary_template', '{raw_json}')
        
        current_ptr = start_pos
        file_size = os.path.getsize(file_path)
        actual_end = end_pos if end_pos else file_size
        total_work = actual_end - start_pos

        with open(file_path, "r", encoding=encoding) as f:
            # 輔助跳過開頭 (正確處理字元編碼偏移量)
            # 注意：在文本模式下 seek 到 start_pos 可能不準確，
            # 但如果是純 ASCII 或 UTF-8 且 start_pos 是字元偏移量，則需小心。
            # 這裡沿用原本的「讀取並拋棄」策略以確保字元一致性。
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
                
                # --- 智慧切片：向後尋找最近的句末或換行 ---
                # 如果讀取的最後一個字元不是結尾標點，且尚未到達檔案末尾
                end_marks = ['\n', '。', '！', '？', '!', '?', '；']
                if chunk_content[-1] not in end_marks:
                    lookahead_limit = int(step * 0.3) # 最多往後找 30% 步長
                    lookahead = f.read(lookahead_limit)
                    if lookahead:
                        # 尋找最近的標點
                        first_mark_pos = -1
                        for i, char in enumerate(lookahead):
                            if char in end_marks:
                                first_mark_pos = i
                                break
                        
                        if first_mark_pos != -1:
                            # 補足到標點位置
                            extra = lookahead[:first_mark_pos + 1]
                            chunk_content += extra
                            # 將剩餘的退回檔案指標
                            # 注意：這在文本模式下可能不安全，但在許多 Python 環境中運作良好
                            # 為了精確度，我們改用 tell/seek 組合（若支援）
                            # 這裡使用簡單的 seek 退回
                            f.seek(f.tell() - (len(lookahead) - len(extra)))
                        else:
                            # 沒找到標點，則維持原樣 (或在此處選擇在空格處切斷)
                            f.seek(f.tell() - len(lookahead))
                
                next_ptr = current_ptr + len(chunk_content)
                progress = ((current_ptr - start_pos) / total_work * 100) if total_work > 0 else 100.0
                log_info(f"分析中: {progress:6.2f}% | 偏移量: {current_ptr} -> {next_ptr} (長度: {len(chunk_content)})")
                
                # A. 取得與壓縮背景知識
                current_knowledge = self.summarizer_mod.summarize(self.storage.data, summary_template)
                threshold = self.config.get("knowledge_threshold", 5000)
                
                # 判斷是否需要壓縮 (改用 Token 數判斷更精確)
                current_tokens = self.analyzer.calculate_tokens(current_knowledge)
                token_threshold = self.config.get("token_threshold", 3000) # 預設 3k tokens
                
                if current_tokens > token_threshold:
                    current_knowledge = self.km.compress_knowledge(
                        current_knowledge, 
                        compress_tpl, 
                        token_threshold, 
                        self.config.get("max_compression_cycles", 3),
                        self.config.get("compression_fallback_threshold", 500),
                        is_token_based=True
                    )
                
                # B. 獲取增量更新
                output_format = getattr(self.summarizer_mod, 'get_output_format', lambda: "")()
                prompt_template = self.prompts.get(prompt_key, self.prompts.get("epic_analysis", ""))
                
                incremental_text = self.km.get_incremental_update(
                    prompt_template, current_knowledge, chunk_content, output_format, inc_instr
                )
                incremental_json = extract_json(incremental_text)
                
                # C. 合併
                if incremental_json:
                    merged_text = self.km.smart_merge(self.storage.data, incremental_json, merge_tpl)
                    merged_json = extract_json(merged_text)
                    
                    if merged_json:
                        self.storage.data = merged_json
                    else:
                        log_warn("智能合併 JSON 解析失敗，將使用簡單追加模式回退。")
                        self.storage.update(incremental_json)
                    
                    # D. 儲存
                    ver_filename = output_filename.replace(".json", f"_{next_ptr}.json")
                    self.storage.save(self.processed_dir, filename=ver_filename)
                    self.storage.save(self.processed_dir, filename=output_filename)
                else:
                    log_warn(f"在區段 {current_ptr}-{next_ptr} 未獲取到有效的 JSON 更新。")

                current_ptr = next_ptr
        
        # 最終報告
        log_info("=" * 30)
        log_info(f"分析完成！總計消耗：")
        log_info(f"  - Input Tokens:  {self.analyzer.total_input_tokens}")
        log_info(f"  - Output Tokens: {self.analyzer.total_output_tokens}")
        log_info(f"  - 總計 Tokens:   {self.analyzer.total_input_tokens + self.analyzer.total_output_tokens}")
        log_info("=" * 30)
