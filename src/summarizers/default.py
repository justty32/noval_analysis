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
    
    # 計算各個核心欄位的數量
    context_vars = {
        "num_factions": len(data.get("factions", [])),
        "num_characters": len(data.get("characters", [])),
        "num_world_elements": len(data.get("world_building", [])),
        "num_events": len(data.get("events", [])),
        "raw_json": json.dumps(data, ensure_ascii=False, indent=2)
    }
    
    # 將 JSON 內容按欄位加入，若不存在則顯示為空列表
    for key in ["factions", "characters", "world_building", "events"]:
        value = data.get(key, [])
        context_vars[key] = json.dumps(value, ensure_ascii=False)

    try:
        # 使用 format_map 配合 SafeDict 來確保穩定性
        return template.format_map(SafeDict(**context_vars))
    except Exception as e:
        # 即使報錯也回傳一個基本的 JSON 內容
        return "摘要格式化失敗。原始數據：\n" + context_vars["raw_json"]

def get_output_format():
    """
    定義此摘要模組期望的 LLM 輸出格式。
    """
    return """
請嚴格以 JSON 格式輸出，必須包含以下欄位 (若本區段無相關內容則回傳空列表)：
{
  "factions": [],
  "characters": [],
  "world_building": [],
  "events": []
}
"""
