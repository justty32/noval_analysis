import os
import litellm
from utils import log_error, log_info

# 預設禁用 litellm 的 telemetry
litellm.telemetry = False

class NovelAnalyzer:
    def __init__(self, config, prompts):
        self.config = config
        self.prompts = prompts
        self.default_model = self.config['model_name']
        
        # 多模型配置
        self.models_config = self.config.get("models", {})
        
        # 追蹤 Token 消耗
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        
        # 處理 API Key 與 Base URL
        ollama_url = self.config.get("ollama_url", "")
        self.api_base = ollama_url.replace("/api/chat", "") if ollama_url else None

    def _get_model(self, task_type=None):
        """根據任務類型獲取模型名稱。"""
        model = self.models_config.get(task_type, self.default_model)
        # 如果是 Ollama 但沒有前綴，自動補足
        if self.api_base and "/" not in model:
            model = f"ollama/{model}"
        return model

    def calculate_tokens(self, text, model=None):
        """計算給定文本的 Token 數量。"""
        if not text: return 0
        target_model = model or self.default_model
        try:
            return litellm.token_counter(model=target_model, text=text)
        except:
            return len(text) // 2

    def analyze_chapter_raw(self, full_prompt, system_prompt=None, task_type=None):
        """
        使用 litellm 進行統一的 LLM 調用，支援模型路由。
        """
        model = self._get_model(task_type)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": full_prompt})

        try:
            response = litellm.completion(
                model=model,
                messages=messages,
                api_base=self.api_base,
                temperature=self.config.get('temperature', 0.1),
                max_tokens=self.config.get('max_tokens', 4096),
                num_retries=self.config.get('max_retries', 2)
            )
            
            usage = getattr(response, 'usage', None)
            if usage:
                self.total_input_tokens += getattr(usage, 'prompt_tokens', 0)
                self.total_output_tokens += getattr(usage, 'completion_tokens', 0)
            
            return response.choices[0].message.content
        except Exception as e:
            log_error(f"LLM 調用失敗 ({model}): {e}")
            return ""

    def analyze_chapter(self, content, current_knowledge):
        prompt = self.prompts['analysis_prompt'].format(
            current_knowledge=current_knowledge,
            chapter_content=content
        )
        return self.analyze_chapter_raw(prompt, task_type="extraction")
