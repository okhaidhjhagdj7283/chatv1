import aiosqlite
import json
import time
from config import DB_PATH

class Database:
    def __init__(self):
        self.path = DB_PATH

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.executescript("""
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                channel_id TEXT,
                user_id TEXT,
                username TEXT,
                content TEXT,
                created_at REAL
            );

            CREATE TABLE IF NOT EXISTS user_memory (
                user_id TEXT,
                channel_id TEXT,
                username TEXT,
                interests TEXT DEFAULT '[]',
                tone TEXT DEFAULT 'neutral',
                relationship REAL DEFAULT 0,
                facts TEXT DEFAULT '[]',
                last_seen REAL,
                PRIMARY KEY(user_id, channel_id)
            );

            CREATE TABLE IF NOT EXISTS channel_memory (
                channel_id TEXT PRIMARY KEY,
                topics TEXT DEFAULT '[]',
                vibe TEXT DEFAULT 'neutral',
                summary TEXT DEFAULT '',
                updated_at REAL
            );

            CREATE TABLE IF NOT EXISTS bot_stats (
                date TEXT PRIMARY KEY,
                sent_count INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS learning_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note TEXT,
                created_at REAL
            );
            """)
            await db.commit()

    async def save_message(self, message_id, channel_id, user_id, username, content):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("""
            INSERT OR IGNORE INTO messages VALUES (?, ?, ?, ?, ?, ?)
            """, (message_id, str(channel_id), str(user_id), username, content[:2000], time.time()))
            await db.commit()

    async def get_recent_messages(self, channel_id, limit=30):
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("""
            SELECT username, content FROM messages
            WHERE channel_id=?
            ORDER BY created_at DESC
            LIMIT ?
            """, (str(channel_id), limit))
            rows = await cur.fetchall()
            return list(reversed(rows))

    async def update_user_memory(self, user_id, channel_id, username, content):
        content_l = content.lower()
        interests = []

        keywords = {
            "crypto": ["airdrop", "token", "btc", "eth", "wallet", "chain", "nft"],
            "tech": ["code", "api", "server", "bot", "deploy", "bug", "repo"],
            "gaming": ["game", "rank", "match", "gg"],
            "ai": ["ai", "agent", "gpt", "model", "prompt"]
        }

        for topic, words in keywords.items():
            if any(w in content_l for w in words):
                interests.append(topic)

        tone = "playful" if any(x in content_l for x in ["haha", "lol", "😂", "🤣"]) else \
               "questioning" if "?" in content_l else "neutral"

        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("""
            SELECT interests, relationship, facts FROM user_memory
            WHERE user_id=? AND channel_id=?
            """, (str(user_id), str(channel_id)))
            row = await cur.fetchone()

            old_interests = set(json.loads(row[0])) if row else set()
            old_rel = float(row[1]) if row else 0
            old_facts = json.loads(row[2]) if row else []

            old_interests.update(interests)
            relationship = min(10, old_rel + 0.05)

            await db.execute("""
            INSERT INTO user_memory(user_id, channel_id, username, interests, tone, relationship, facts, last_seen)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, channel_id)
            DO UPDATE SET
                username=excluded.username,
                interests=excluded.interests,
                tone=excluded.tone,
                relationship=excluded.relationship,
                facts=excluded.facts,
                last_seen=excluded.last_seen
            """, (
                str(user_id), str(channel_id), username,
                json.dumps(list(old_interests), ensure_ascii=False),
                tone,
                relationship,
                json.dumps(old_facts, ensure_ascii=False),
                time.time()
            ))
            await db.commit()

    async def get_user_memory(self, user_id, channel_id):
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("""
            SELECT interests, tone, relationship, facts FROM user_memory
            WHERE user_id=? AND channel_id=?
            """, (str(user_id), str(channel_id)))
            row = await cur.fetchone()
            if not row:
                return {
                    "interests": [],
                    "tone": "neutral",
                    "relationship": 0,
                    "facts": []
                }
            return {
                "interests": json.loads(row[0]),
                "tone": row[1],
                "relationship": row[2],
                "facts": json.loads(row[3])
            }

    async def increment_sent_count(self, date):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("""
            INSERT INTO bot_stats(date, sent_count)
            VALUES (?, 1)
            ON CONFLICT(date)
            DO UPDATE SET sent_count = sent_count + 1
            """, (date,))
            await db.commit()

    async def get_sent_count(self, date):
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("SELECT sent_count FROM bot_stats WHERE date=?", (date,))
            row = await cur.fetchone()
            return row[0] if row else 0

    async def save_learning_note(self, note):
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT INTO learning_notes(note, created_at) VALUES (?, ?)",
                (note, time.time())
            )
            await db.commit()
