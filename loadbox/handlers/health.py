import time


class HealthHandler:
    def __init__(self):
        self._started_at = time.time()

    def handle(self):
        return {
            "status": 200,
            "body": {
                "ok": True,
                "uptime_s": int(time.time() - self._started_at),
            },
        }
