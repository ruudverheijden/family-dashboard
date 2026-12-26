"""Instance-owned dependencies; no shared sessions, cache or scheduler state."""

from .auth import Authentication
from .db import Database
from .integrations.caldav import CalendarSync
from .integrations.contacts import ContactSync
from .integrations.immich import PhotoLibrary
from .integrations.weather import Weather
from .maintenance import Maintenance


class Runtime:
    def __init__(self, config):
        self.maintenance = Maintenance()
        self.backup_error = None
        self.database = Database(config.data_dir)
        self.auth = Authentication(self.database, config.admin_password, config.cookie_secure)
        self.weather = Weather(self.database)
        self.calendars = CalendarSync(self.database)
        self.contacts = ContactSync(self.database)
        self.photos = PhotoLibrary(self.database, config.cache_dir, config.cache_limit)
