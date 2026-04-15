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
        
        # 處理 API Key 與 Base URL
        # litellm 會自動從環境變數讀取 GEMINI_API_KEY
        # 如果是 Ollama，通常需要指定 api_base (例如 http://localhost:11434)
        ollama_url = self.config.get("ollama_url", "")
        self.api_base = ollama_url.replace("/api/chat", "") if ollama_url else None
        
        # 如果模型名稱中沒有前綴且有 api_base，自動加上 ollama/ 前綴
        if self.api_base and "/" not in self.model_name:
            self.model_name = f"ollama/{self.model_name}"

    def analyze_chapter_raw(self, full_prompt, system_prompt=None):
        """
        使用 litellm 進行統一的 LLM 調用，內建重試機制。
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": full_prompt})

        try:
            # litellm.completion 支援多種後端與自動重試 (num_retries)
            response = litellm.completion(
                model=self.model_name,
                messages=messages,
                api_base=self.api_base,
                temperature=self.config.get('temperature', 0.1),
                max_tokens=self.config.get('max_tokens', 4096),
                num_retries=self.config.get('max_retries', 2)
            )
            return response.choices[0].message.content
        except Exception as e:
            log_error(f"LLM 調用失敗 ({self.model_name}): {e}")
            return ""

    def analyze_chapter(self, content, current_knowledge):
        """
        為了向下相容保留此方法，內部調用 analyze_chapter_raw。
        """
        prompt = self.prompts['analysis_prompt'].format(
            current_knowledge=current_knowledge,
            chapter_content=content
        )
        return self.analyze_chapter_raw(prompt)
