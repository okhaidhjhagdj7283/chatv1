class MemoryBuilder:
    def format_recent(self, rows):
        if not rows:
            return "No recent context."
        lines = []
        for username, content in rows[-20:]:
            if content:
                lines.append(f"{username}: {content[:180]}")
        return "\n".join(lines)

    def format_user_memory(self, memory):
        return {
            "interests": memory.get("interests", []),
            "tone": memory.get("tone", "neutral"),
            "relationship": round(memory.get("relationship", 0), 2),
            "facts": memory.get("facts", [])
        }
