import subprocess


class MetricsHandler:
    def __init__(self):
        self._pods = ["alpha", "beta", "gamma", "delta"]

    def handle(self, pod_index):
        if not isinstance(pod_index, int):
            return {"status": 400, "body": b""}
        if pod_index < 0 or pod_index >= len(self._pods):
            return {"status": 400, "body": b""}
        pod = self._pods[pod_index]
        result = subprocess.run(
            ["cat", "/proc/loadbox/{}.stat".format(pod)],
            capture_output=True,
        )
        return {"status": 200, "body": result.stdout}
