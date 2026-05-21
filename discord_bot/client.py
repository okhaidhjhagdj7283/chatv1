import discord
import asyncio
from datetime import datetime
from config import (
    DISCORD_BOT_TOKEN,
    ALLOWED_CHANNEL_IDS,
    DAILY_LIMIT,
    GLOBAL_COOLDOWN,
    USER_COOLDOWN,
    MAX_THREAD_REPLIES
)
from database.db import Database
from core.memory import MemoryBuilder
from core.planner import Planner
from core.agent import Agent
from core.rate_limit import RateLimiter
from tools.web_search import simple_web_hint

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.guilds = True

class DiscordAgentClient(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.db = Database()
        self.memory = MemoryBuilder()
        self.planner = Planner()
        self.agent = Agent()
        self.rate = RateLimiter(GLOBAL_COOLDOWN, USER_COOLDOWN)
        self.thread_counts = {}

    async def setup_hook(self):
        await self.db.init()

    async def on_ready(self):
        print(f"✅ Logged in as {self.user} | ID: {self.user.id}")

    def channel_allowed(self, channel_id):
        if not ALLOWED_CHANNEL_IDS:
            return True
        return int(channel_id) in ALLOWED_CHANNEL_IDS

    async def on_message(self, message):
        if message.author.bot:
            return

        if not self.channel_allowed(message.channel.id):
            return

        content = message.content.strip()
        if not content:
            return

        today = datetime.now().date().isoformat()
        sent_count = await self.db.get_sent_count(today)
        if sent_count >= DAILY_LIMIT:
            return

        await self.db.save_message(
            str(message.id),
            str(message.channel.id),
            str(message.author.id),
            message.author.display_name,
            content
        )

        await self.db.update_user_memory(
            str(message.author.id),
            str(message.channel.id),
            message.author.display_name,
            content
        )

        recent_rows = await self.db.get_recent_messages(message.channel.id, limit=30)
        recent_context = self.memory.format_recent(recent_rows)

        user_mem = await self.db.get_user_memory(message.author.id, message.channel.id)
        user_memory = self.memory.format_user_memory(user_mem)

        plan = await self.planner.decide(
            self.user.id,
            message,
            recent_context,
            user_memory
        )

        if not plan.get("should_reply"):
            return

        if float(plan.get("confidence", 0)) < 0.45:
            return

        thread_key = f"{message.channel.id}:{message.author.id}"
        current_thread_count = self.thread_counts.get(thread_key, 0)
        direct = self.user.mentioned_in(message)

        replied_to_bot = False
        if message.reference and message.reference.resolved:
            ref = message.reference.resolved
            replied_to_bot = getattr(ref.author, "id", None) == self.user.id

        if not direct and not replied_to_bot:
            if not self.rate.can_reply(message.author.id):
                return
        else:
            if current_thread_count >= MAX_THREAD_REPLIES:
                return

        tool_result = None
        if plan.get("need_tool"):
            tool_result = await simple_web_hint(content)

        async with message.channel.typing():
            await asyncio.sleep(min(6, max(1.2, len(content) / 35)))
            reply = await self.agent.generate_reply(
                message,
                recent_context,
                user_memory,
                plan,
                tool_result
            )

        if not reply:
            return

        await message.reply(reply, mention_author=False)

        await self.db.increment_sent_count(today)
        self.rate.record(message.author.id)

        if direct or replied_to_bot:
            self.thread_counts[thread_key] = current_thread_count + 1
        else:
            self.thread_counts[thread_key] = 0

def run():
    client = DiscordAgentClient()
    client.run(DISCORD_BOT_TOKEN)
