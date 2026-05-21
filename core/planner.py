import json
import re
from core.llm import LLM

class Planner:
    def __init__(self):
        self.llm = LLM()

    async def decide(self, bot_id, message, recent_context, user_memory):
        content = message.content.strip()
        mentioned = f"<@{bot_id}>" in content or f"<@!{bot_id}>" in content
        replied_to_bot = False

        if message.reference and message.reference.resolved:
            ref = message.reference.resolved
            if getattr(ref.author, "id", None) == bot_id:
                replied_to_bot = True

        if mentioned or replied_to_bot:
            return {
                "should_reply": True,
                "reason": "direct_interaction",
                "style": "natural_short",
                "need_tool": False,
                "confidence": 1.0
            }

        if len(content) < 3:
            return {
                "should_reply": False,
                "reason": "too_short",
                "style": "none",
                "need_tool": False,
                "confidence": 0.1
            }

        prompt = f"""
Bạn là decision planner cho Discord bot.

Nhiệm vụ: quyết định bot có nên trả lời tin nhắn này không.

Recent context:
{recent_context}

User memory:
{user_memory}

Current message:
{content}

Trả về JSON duy nhất:
{{
  "should_reply": true/false,
  "reason": "short reason",
  "style": "casual|technical|supportive|funny|none",
  "need_tool": true/false,
  "confidence": 0.0-1.0
}}

Quy tắc:
- Không trả lời mọi tin.
- Chỉ trả lời nếu có giá trị hoặc câu hỏi rõ.
- Nếu chỉ là chat nội bộ không cần bot thì false.
- Nếu câu hỏi cần dữ liệu mới thì need_tool true.
"""
        try:
            out = await self.llm.chat(
                [{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=180
            )
            match = re.search(r"\{.*\}", out, re.S)
            if not match:
                raise ValueError("No JSON")
            data = json.loads(match.group())
            data["confidence"] = float(data.get("confidence", 0.5))
            return data
        except Exception:
            return {
                "should_reply": "?" in content,
                "reason": "fallback",
                "style": "casual",
                "need_tool": False,
                "confidence": 0.45
            }
