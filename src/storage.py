import os
from utils import atomic_save_json, log_info, log_error

class NovelStorage:
    def __init__(self, data=None):
        self.data = data if data is not None else {}

    def update(self, new_data):
        """簡單更新，主要用於追加列表資料。"""
        if not isinstance(new_data, dict):
            return
            
        for key, value in new_data.items():
            if isinstance(value, list):
                if key not in self.data or not isinstance(self.data[key], list):
                    self.data[key] = []
                # 簡單追加合併
                self.data[key].extend(value)
            else:
                # 非列表資料則直接覆蓋
                self.data[key] = value

    def save(self, output_dir, filename="novel_knowledge.json"):
        """使用原子寫入保存數據，確保不會因系統中斷損毀檔案。"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        output_path = os.path.join(output_dir, filename)
        try:
            atomic_save_json(self.data, output_path)
            # log_info(f"數據已安全儲存至: {output_path}")
        except Exception as e:
            log_error(f"儲存檔案時發生錯誤 ({output_path}): {e}")
