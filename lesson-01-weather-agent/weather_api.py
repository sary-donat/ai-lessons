# ============================================================
# סוכן מזג אוויר - גרסת API
# כאן אנחנו כותבים בעצמנו את כל הלולאה של הסוכן
# התקנה:  pip install anthropic
# ============================================================

import anthropic

# ---------- 1. הכלי שלנו: פונקציית Python רגילה ----------
def get_weather(city):
    data = {"ירושלים": 18, "תל אביב": 24, "חיפה": 21}
    if city in data:
        return f"הטמפרטורה ב{city} היא {data[city]} מעלות"
    return f"אין נתונים על העיר {city}"


# ---------- 2. תיאור הכלי למודל (בפורמט JSON) ----------
# המודל לא רואה את הקוד שלנו, רק את התיאור הזה.
# לפיו הוא מבין מה הכלי עושה ואיזה קלט הוא מקבל.
tools = [
    {
        "name": "get_weather",
        "description": "מחזיר את הטמפרטורה הנוכחית בעיר מסוימת",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "שם העיר בעברית"}
            },
            "required": ["city"],
        },
    }
]

# ---------- 3. החיבור לשרת ----------
client = anthropic.Anthropic()  # קורא את המפתח מ-ANTHROPIC_API_KEY

# היסטוריית השיחה - אנחנו אחראים לנהל אותה
messages = [{"role": "user", "content": "באיזו עיר יותר חם היום, ירושלים או חיפה?"}]

# ---------- 4. לולאת הסוכן ----------
while True:
    # שולחים למודל את כל השיחה עד עכשיו + רשימת הכלים
    response = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=16000,
        tools=tools,
        messages=messages,
    )

    # אם המודל לא ביקש כלי - הוא סיים, יוצאים מהלולאה
    if response.stop_reason != "tool_use":
        break

    # שומרים בהיסטוריה את מה שהמודל אמר (כולל הבקשה להפעיל כלי)
    messages.append({"role": "assistant", "content": response.content})

    # עוברים על כל בקשות הכלים ומריצים אותן בעצמנו
    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            print(f"🔧 המודל ביקש: {block.name}({block.input})")
            result = get_weather(block.input["city"])
            print(f"   ↩ התוצאה: {result}")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,  # מקשר את התוצאה לבקשה המתאימה
                "content": result,
            })

    # מחזירים את כל התוצאות למודל בהודעה אחת, וחוזרים לתחילת הלולאה
    messages.append({"role": "user", "content": tool_results})

# ---------- 5. התשובה הסופית ----------
for block in response.content:
    if block.type == "text":
        print("\n✅ תשובה:", block.text)
