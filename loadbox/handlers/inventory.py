import subprocess


_ALLOWED_BUCKETS = frozenset({"appstore", "aftstore", "scratch", "stage"})


class InventoryHandler:
    def __init__(self, allowed=None):
        self._allowed = frozenset(allowed) if allowed is not None else _ALLOWED_BUCKETS

    def handle(self, bucket_name):
        if bucket_name not in self._allowed:
            return {"status": 400, "body": b""}
        result = subprocess.run(
            ["ls", "-1", "/var/loadbox/{}".format(bucket_name)],
            capture_output=True,
        )
        lines = result.stdout.decode("utf-8", errors="replace").splitlines()
        return {"status": 200, "body": lines}
