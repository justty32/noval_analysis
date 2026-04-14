import json

def summarize(data, template):
    """
    僅提取角色資訊作為背景知識。
    """
    if not data or "characters" not in data:
        return "目前尚無已知角色資訊。"
    
    characters = data.get("characters", [])
    
    context_vars = {
        "num_characters": len(characters),
        "character_list": json.dumps(characters, ensure_ascii=False, indent=2),
        "raw_json": json.dumps({"characters": characters}, ensure_ascii=False)
    }

    # 這裡我們自定義一個簡單的摘要邏輯，無視傳入的複雜 template
    return f"目前已記錄角色共 {context_vars['num_characters']} 名：\n{context_vars['character_list']}"

def get_output_format():
    """
    強制要求 LLM 僅輸出角色相關的結構。
    """
    return """
請注意：本次分析僅需提取角色資訊。請嚴格以以下 JSON 格式輸出：
{
  "characters": [
    {
      "name": "角色名稱",
      "identity": "身份/職位",
      "description": "性格或外貌特徵",
      "relations": [{"target": "對象姓名", "type": "關係類型"}]
    }
  ]
}
"""
