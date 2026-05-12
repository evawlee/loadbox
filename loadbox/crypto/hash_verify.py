import hashlib

from loadbox.salts.salt_table import default_table


def _compute_expected(file_guid, kid, salt):
    h = hashlib.sha256()
    h.update(salt)
    h.update(b":")
    h.update(str(kid).encode("utf-8"))
    h.update(b":")
    h.update(file_guid.encode("utf-8"))
    return h.hexdigest()


def verify_hash(file_guid, kid, provided_h, table=None):
    if table is None:
        table = default_table()
    salt = table.get(kid)
    expected = _compute_expected(file_guid, kid, salt)
    return provided_h == expected
