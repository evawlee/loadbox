_DEFAULT_SALTS = [
    b"ah9aith0iephie3aen1jaim9zee3vee7",
    b"choh3jiZeen1Eingiezi3vohpheech1G",
    b"ohngeexieth1ushui8aDohh4eiL5xae3",
    b"Iesh7nahQua8eeh4ezohphae1ohG2di7",
    b"chee3CahPaeg9oof2iezeefee1AhVo2A",
    b"thie4eN9aighuaqu1aequi5neek1aiCh",
    b"voo4Eipe7eel3agei6yaiNeeBu5koo1u",
    b"shoh3aeXei1Pee8gohwoo3choo4nei9I",
]


class SaltTable:
    def __init__(self, salts=None):
        self._salts = list(salts) if salts is not None else list(_DEFAULT_SALTS)

    def size(self):
        return len(self._salts)

    def get(self, kid):
        return self._salts[kid]

    def to_list(self):
        return list(self._salts)


_default_instance = None


def default_table():
    global _default_instance
    if _default_instance is None:
        _default_instance = SaltTable()
    return _default_instance
