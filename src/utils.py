import json
import importlib.util
import re
import os
import tempfile
import sys

def log_info(msg):
    print(f"[\033[94mINFO\033[0m] {msg}")

def log_warn(msg):
    print(f"[\033[93mWARN\033[0m] {msg}")

def log_error(msg):
    print(f"[\033[91mERROR\033[0m] {msg}", file=sys.stderr)

def load_summarizer(file_path):
    spec = importlib.util.spec_from_file_location("summarizer_module", file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def parse_size(size_str):
    if size_str is None: return None
    size_str = size_str.lower().strip()
    if size_str.endswith('k'): return int(float(size_str[:-1]) * 1000)
    if size_str.endswith('m'): return int(float(size_str[:-1]) * 1000000)
    return int(size_str)

def atomic_save_json(data, file_path):
    """原子寫入 JSON 檔案，避免因中斷導致損壞。"""
    dir_name = os.path.dirname(file_path)
    if not os.path.exists(dir_name):
        os.makedirs(dir_name)
    
    with tempfile.NamedTemporaryFile('w', dir=dir_name, delete=False, encoding='utf-8', suffix='.tmp') as tf:
        json.dump(data, tf, ensure_ascii=False, indent=4)
        temp_name = tf.name
    
    max_retries = 3
    import time
    for i in range(max_retries):
        try:
            if os.path.exists(file_path):
                os.replace(temp_name, file_path)
            else:
                os.rename(temp_name, file_path)
            break
        except OSError as e:
            if i == max_retries - 1:
                log_error(f"無法寫入檔案 {file_path} (已重試 {max_retries} 次): {e}")
                if os.path.exists(temp_name): os.remove(temp_name)
                raise e
            time.sleep(0.1)

def extract_json(text):
    if not text:
        return None
    
    # 優先嘗試尋找 Markdown 程式碼區塊
    code_block_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if code_block_match:
        text = code_block_match.group(1)
    
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start == -1 or end == 0:
            return None
        
        json_str = text[start:end]
        
        # 基本修復邏輯
        def try_parse(s):
            try:
                return json.loads(s)
            except json.JSONDecodeError:
                return None

        # 1. 原始嘗試
        result = try_parse(json_str)
        if result is not None: return result
        
        # 2. 修復字串內未逸出的換行符 (Heuristic)
        fixed_str = ""
        in_string = False
        escaped = False
        for char in json_str:
            if char == '"' and not escaped:
                in_string = not in_string
            if char == '\n' and in_string:
                fixed_str += '\\n'
            elif char == '\r' and in_string:
                fixed_str += '\\r'
            else:
                fixed_str += char
            
            if char == '\\' and not escaped:
                escaped = True
            else:
                escaped = False
        json_str = fixed_str
        
        result = try_parse(json_str)
        if result is not None: return result
        
        # 3. 修復括號不匹配 (僅補足結尾花括號)
        open_braces = json_str.count('{')
        close_braces = json_str.count('}')
        if open_braces > close_braces:
            json_str += "}" * (open_braces - close_braces)
        
        result = try_parse(json_str)
        if result is not None: return result
        
        # 4. 修復多餘逗號 (處理 [1, 2, ] 或 {"a":1, })
        json_str = re.sub(r',\s*([\]}])', r'\1', json_str)
        
        result = try_parse(json_str)
        if result is not None: return result
        
        return None
    except Exception as e:
        log_error(f"JSON 提取失敗: {e}")
        return None
