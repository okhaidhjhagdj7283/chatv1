import random
from core.llm import LLM
from core.personality import PERSONALITY
from core.critic import Critic
from config import EMOJI_RATE, BOT_NAME

class Agent:
    def __init__(self):
        self.llm = LLM()
        self.critic = Critic()

    async def generate_reply(self, message, recent_context, user_memory, plan, tool_result=None):
        emoji_rule = "Có thể dùng emoji rất ít." if random.random() < EMOJI_RATE else "Không dùng emoji."

        system = f"""
{PERSONALITY}

Luật trả lời:
- Trả lời như một thành viên Discord tự nhiên.
- Ngắn, đúng trọng tâm, không văn mẫu.
- Không nói mình là AI trừ khi bị hỏi trực tiếp.
- Không giả danh người thật.
- Không bịa thông tin.
- {emoji_rule}
- Output chỉ gồm nội dung tin nhắn.
"""

        user = f"""
Recent chat:
{recent_context}

User memory:
{user_memory}

Decision plan:
{plan}

Tool result:
{tool_result or "None"}

Message cần trả lời:
{message.author.display_name}: {message.content}

Viết câu trả lời Discord tự nhiên:
"""

        for _ in range(3):
            reply = await self.llm.chat(
                [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                temperature=0.75,
                max_tokens=260
            )
            reply = self.critic.clean(reply)

            if not self.critic.is_bad(reply):
                return reply

        return "hmm cái này mình chưa chắc lắm"
