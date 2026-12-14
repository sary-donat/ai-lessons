# ============================================================
# סוכן מזג אוויר - גרסת SDK
# ה-SDK מנהל את הלולאה בשבילנו
# התקנה:  pip install claude-agent-sdk
# ============================================================

import asyncio
from claude_agent_sdk import (
    tool,
    create_sdk_mcp_server,
    query,
    ClaudeAgentOptions,
    ResultMessage,
)

# ---------- 1. הכלי שלנו ----------
# הדקורטור @tool מחליף את תיאור ה-JSON מגרסת ה-API:
# שם הכלי, תיאור, ואיזה קלט הוא מקבל
@tool("get_weather", "מחזיר את הטמפרטורה הנוכחית בעיר מסוימת", {"city": str})
async def get_weather(args):
    data = {"ירושלים": 18, "תל אביב": 24, "חיפה": 21}
    city = args["city"]
    if city in data:
        text = f"הטמפרטורה ב{city} היא {data[city]} מעלות"
    else:
        text = f"אין נתונים על העיר {city}"
    # ה-SDK מצפה לתוצאה בפורמט הזה
    return {"content": [{"type": "text", "text": text}]}


# ---------- 2. "אורזים" את הכלי כדי שה-SDK יוכל להשתמש בו ----------
weather_server = create_sdk_mcp_server(name="weather", version="1.0.0", tools=[get_weather])


# ---------- 3. מריצים את הסוכן ----------
async def main():
    options = ClaudeAgentOptions(
        model="claude-opus-5-5",
        mcp_servers={"weather": weather_server},
        tools=[],  # מבטלים את הכלים המובנים (קבצים וכו') - לא צריך אותם כאן
        allowed_tools=["mcp__weather__get_weather"],  # מאשרים מראש את הכלי שלנו
    )

    # זהו! אין לולאה שלנו, אין היסטוריה, אין tool_result.
    # ה-SDK שולח, מפעיל את הכלי, מחזיר תוצאות - ורק מדווח לנו.
    async for message in query(
        prompt="באיזו עיר יותר חם היום, ירושלים או חיפה?",
        options=options,
    ):
        if isinstance(message, ResultMessage):
            print("✅ תשובה:", message.result)


asyncio.run(main())
