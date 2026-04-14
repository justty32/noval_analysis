from litellm import completion

class NovelAnalyzer:
    def __init__(self, config, prompts):
        self.config = config
        self.prompts = prompts

    def analyze_chapter_raw(self, full_prompt):
        """
        直接接收完整的 Prompt 字串並調用 LLM。
        """
        response = completion(
            model=self.config['model_name'],
            messages=[{"content": full_prompt, "role": "user"}],
            temperature=self.config.get('temperature', 0.2),
            max_tokens=self.config.get('max_tokens', 4096)
        )
        return response.choices[0].message.content

    def analyze_chapter(self, content, current_knowledge):
        # 為了保持向下相容
        prompt = self.prompts['analysis_prompt'].format(
            current_knowledge=current_knowledge,
            chapter_content=content
        )
        return self.analyze_chapter_raw(prompt)
