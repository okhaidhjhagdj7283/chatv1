import time
from collections import defaultdict

class RateLimiter:
    def __init__(self, global_cd, user_cd):
        self.global_cd = global_cd
        self.user_cd = user_cd
        self.last_global = 0
        self.last_user = defaultdict(float)

    def can_reply(self, user_id):
        now = time.time()
        if now - self.last_global < self.global_cd:
            return False
        if now - self.last_user[str(user_id)] < self.user_cd:
            return False
        return True

    def record(self, user_id):
        now = time.time()
        self.last_global = now
        self.last_user[str(user_id)] = now
