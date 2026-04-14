import json
import requests
import os
import time

class NovelAnalyzer:
    def __init__(self, config, prompts):
        self.config = config
        self.prompts = prompts
        # 如果有設定 ollama_url 則使用本地 Ollama
        self.ollama_url = self.config.get("ollama_url")
        # 否則從環境變數獲取 Gemini API Key
        self.api_key = os.environ.get("GEMINI_API_KEY") if not self.ollama_url else None

    def analyze_chapter_raw(self, full_prompt):
        """
        支援本地 Ollama 與 Google Gemini 的雙重調用邏輯。
        """
        model_name = self.config['model_name']

        # --- Ollama 調用路徑 ---
        if self.ollama_url:
            payload = {
                "model": model_name,
                "messages": [{"role": "user", "content": full_prompt}],
                "stream": False,
                "options": {
                    "temperature": self.config.get('temperature', 0.1),
                    "num_predict": self.config.get('max_tokens', 4096)
                }
            }
            try:
                response = requests.post(self.ollama_url, json=payload, timeout=180) # 小說分析可能較慢
                response.raise_for_status()
                data = response.json()
                return data['message']['content']
            except Exception as e:
                print(f"Ollama 調用失敗: {e}")
                return ""

        # --- Google Gemini 原生調用路徑 (備用) ---
        else:
            model_clean_name = model_name.replace("gemini/", "")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_clean_name}:generateContent?key={self.api_key}"
            payload = {
                "contents": [{"parts": [{"text": full_prompt}]}],
                "generationConfig": {
                    "temperature": self.config.get('temperature', 0.2),
                    "maxOutputTokens": self.config.get('max_tokens', 4096)
                }
            }
            headers = {'Content-Type': 'application/json'}
            try:
                response = requests.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text']
            except Exception as e:
                print(f"Gemini API 調用失敗: {e}")
                return ""

    def analyze_chapter(self, content, current_knowledge):
        prompt = self.prompts['analysis_prompt'].format(
            current_knowledge=current_knowledge,
            chapter_content=content
        )
        return self.analyze_chapter_raw(prompt)
