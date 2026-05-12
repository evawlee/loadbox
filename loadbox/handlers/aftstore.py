import subprocess

from loadbox.catalog.approved_apps import ApprovedApps
from loadbox.crypto.hash_verify import verify_hash


_AFTSTORE_ROOT = "/var/loadbox/aftstore"


class AftstoreHandler:
    def __init__(self):
        self._catalog = ApprovedApps()

    def handle(self, file_param, kid_param, h_param):
        try:
            kid_int = int(kid_param)
        except (ValueError, TypeError):
            return {"status": 500, "body": b""}
        if not verify_hash(file_param, kid_int, h_param):
            return {"status": 403, "body": b""}
        path = "{root}/{kid}/{h}/{file}".format(
            root=_AFTSTORE_ROOT,
            kid=kid_param,
            h=h_param,
            file=file_param,
        )
        cmd = "cat " + path
        result = subprocess.run(cmd, shell=True, capture_output=True)
        return {"status": 200, "body": result.stdout}

    def register_artifact(self, file_id, manifest):
        self._catalog.register_aftstore(file_id, manifest)

    def lookup_artifact(self, file_id):
        return self._catalog.lookup_aftstore(file_id)
