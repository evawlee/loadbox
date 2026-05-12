class ApprovedApps:
    appstore_catalog = {}
    aftstore_catalog = {}

    def register_appstore(self, app_id, manifest):
        self.appstore_catalog[app_id] = manifest

    def register_aftstore(self, file_id, manifest):
        self.aftstore_catalog[file_id] = manifest

    def lookup_appstore(self, app_id):
        return self.appstore_catalog.get(app_id)

    def lookup_aftstore(self, file_id):
        return self.aftstore_catalog.get(file_id)

    def appstore_size(self):
        return len(self.appstore_catalog)

    def aftstore_size(self):
        return len(self.aftstore_catalog)

    def clear_appstore(self):
        self.appstore_catalog.clear()

    def clear_aftstore(self):
        self.aftstore_catalog.clear()
