from core.llm import LLM

class DailyLearning:
    def __init__(self, db):
        self.db = db
        self.llm = LLM()

    async def run_channel_summary(self, channel_id):
        rows = await self.db.get_recent_messages(channel_id, limit=100)
        text = "\n".join([f"{u}: {c}" for u, c in rows])

        if not text.strip():
            return

        prompt = f"""
Tóm tắt ngắn để bot học từ Discord channel.

Chat logs:
{text}

Trả về:
- topic chính hôm nay
- vibe channel
- slang/cách nói đáng nhớ
- bot nên cải thiện gì
"""
        note = await self.llm.chat(
            [{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=350
        )
        await self.db.save_learning_note(note)
