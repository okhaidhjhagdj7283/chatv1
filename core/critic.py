import re

class Critic:
    def clean(self, text):
        text = text.strip()
        text = re.sub(r"^(as an ai|là một ai|tôi là ai).*", "", text, flags=re.I)
        text = text.replace("@everyone", "everyone").replace("@here", "here")
        return text.strip()

    def is_bad(self, text):
        if not text:
            return True
        if len(text) > 700:
            return True

        bad_phrases = [
            "as an ai language model",
            "là một mô hình ai",
            "tôi không có cảm xúc",
            "according to my training"
        ]

        lowered = text.lower()
        return any(x in lowered for x in bad_phrases)
