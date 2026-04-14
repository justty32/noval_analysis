import json

class SafeDict(dict):
    """
    自定義字典，當 key 不存在時回傳原始的 {key} 字串，避免 format 報錯。
    """
    def __missing__(self, key):
        return f"{{{key}}}"

def summarize(data, template):
    """
    接收 JSON 字典與 YAML 範本，返回格式化後的字串。
    """
    if not data:
        return "目前尚無任何已知背景資訊。"
    
    context_vars = {
        "num_factions": len(data.get("factions", [])),
        "num_characters": len(data.get("characters", [])),
        "num_events": len(data.get("events", [])),
        "raw_json": json.dumps(data, ensure_ascii=False, indent=2)
    }
    
    for key, value in data.items():
        if isinstance(value, (list, dict)):
            context_vars[key] = json.dumps(value, ensure_ascii=False)
        else:
            context_vars[key] = str(value)

    try:
        # 使用 format_map 配合 SafeDict 來確保穩定性
        return template.format_map(SafeDict(**context_vars))
    except Exception as e:
        return f"摘要格式化失敗 ({e})。目前原始數據：\n" + context_vars["raw_json"]

def get_output_format():
    """
    定義此摘要模組期望的 LLM 輸出格式。
    """
    return """
請嚴格以 JSON 格式輸出，確保包含以下欄位：
{
  "factions": ["勢力名稱及簡介"],
  "characters": ["人物名稱、身份、特徵"],
  "world_building": ["地理、設定、風俗"],
  "events": ["事件名稱、參與者、影響"]
}
"""
