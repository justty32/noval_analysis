import json
import os

class NovelStorage:
    def __init__(self, data=None):
        self.data = data if data is not None else {}

    def update(self, new_data):
        if not isinstance(new_data, dict):
            return
            
        for key, value in new_data.items():
            if key in self.data and isinstance(self.data[key], list) and isinstance(value, list):
                self.data[key].extend(value)
            else:
                self.data[key] = value

    def save(self, output_dir, filename="novel_settings.json"):
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        output_path = os.path.join(output_dir, filename)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)
