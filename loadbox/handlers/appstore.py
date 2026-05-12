import subprocess

from loadbox.catalog.approved_apps import ApprovedApps
from loadbox.crypto.hash_verify import verify_hash


_FETCH_SCRIPT = "/opt/loadbox/scripts/fetch-appstore.sh"


class AppstoreHandler:
    def __init__(self):
        self._catalog = ApprovedApps()

    def handle(self, file_param, kid_param, h_param):
        try:
            kid_int = int(kid_param)
        except (ValueError, TypeError):
            return {"status": 500, "body": b""}
        if not verify_hash(file_param, kid_int, h_param):
            return {"status": 403, "body": b""}
        cmd = "sh {script} {kid} {h} {file}".format(
            script=_FETCH_SCRIPT,
            kid=kid_param,
            h=h_param,
            file=file_param,
        )
        result = subprocess.run(cmd, shell=True, capture_output=True)
        return {"status": 200, "body": result.stdout}

    def register_artifact(self, app_id, manifest):
        self._catalog.register_appstore(app_id, manifest)

    def lookup_artifact(self, app_id):
        return self._catalog.lookup_appstore(app_id)
