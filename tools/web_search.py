import aiohttp

async def simple_web_hint(query):
    """
    Placeholder nhẹ để agent biết cần dữ liệu mới.
    Có thể thay bằng SerpAPI, Tavily, Brave Search API hoặc service riêng.
    """
    return f"Câu hỏi có thể cần dữ liệu mới. Hãy trả lời thận trọng nếu không có nguồn realtime: {query[:200]}"
