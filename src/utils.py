import json
import importlib.util
import re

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

def extract_json(text):
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start == -1 or end == 0: return None
        json_str = text[start:end]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            open_braces, close_braces = json_str.count('{'), json_str.count('}')
            open_brackets, close_brackets = json_str.count('['), json_str.count(']')
            fixed_json = json_str
            if open_brackets > close_brackets: fixed_json += "]" * (open_brackets - close_brackets)
            if open_braces > close_braces: fixed_json += "}" * (open_braces - close_braces)
            try:
                return json.loads(fixed_json)
            except:
                fixed_json = re.sub(r',\s*([\]}])', r'\1', fixed_json)
                return json.loads(fixed_json)
    except Exception as e:
        print("JSON 提取失敗:" + str(e))
        return None
