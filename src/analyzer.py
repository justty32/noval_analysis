import os
import litellm
from utils import log_error, log_info

# 預設禁用 litellm 的 telemetry
litellm.telemetry = False

class NovelAnalyzer:
    def __init__(self, config, prompts):
        self.config = config
        self.prompts = prompts
        self.model_name = self.config['model_name']
        
        # 追蹤 Token 消耗
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        
        # 處理 API Key 與 Base URL
        ollama_url = self.config.get("ollama_url", "")
        self.api_base = ollama_url.replace("/api/chat", "") if ollama_url else None
        
        if self.api_base and "/" not in self.model_name:
            self.model_name = f"ollama/{self.model_name}"

    def calculate_tokens(self, text):
        """計算給定文本的 Token 數量。"""
        if not text: return 0
        try:
            return litellm.token_counter(model=self.model_name, text=text)
        except:
            # 備援：粗略估計 (1 Token ≒ 2.5 字元 for Chinese)
            return len(text) // 2

    def analyze_chapter_raw(self, full_prompt, system_prompt=None):
        """
        使用 litellm 進行統一的 LLM 調用，並自動記錄 Token 消耗。
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": full_prompt})

        try:
            response = litellm.completion(
                model=self.model_name,
                messages=messages,
                api_base=self.api_base,
                temperature=self.config.get('temperature', 0.1),
                max_tokens=self.config.get('max_tokens', 4096),
                num_retries=self.config.get('max_retries', 2)
            )
            
            # 累加 Token 統計
            usage = getattr(response, 'usage', None)
            if usage:
                self.total_input_tokens += getattr(usage, 'prompt_tokens', 0)
                self.total_output_tokens += getattr(usage, 'completion_tokens', 0)
            
            return response.choices[0].message.content
        except Exception as e:
            log_error(f"LLM 調用失敗 ({self.model_name}): {e}")
            return ""

    def analyze_chapter(self, content, current_knowledge):
        prompt = self.prompts['analysis_prompt'].format(
            current_knowledge=current_knowledge,
            chapter_content=content
        )
        return self.analyze_chapter_raw(prompt)
