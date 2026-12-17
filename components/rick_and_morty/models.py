"""Data models."""


class Episode:
    def __init__(self, id, name, code, character_urls):
        self.id = id
        self.name = name
        self.code = code  # for example "S01E01"
        self.character_urls = character_urls

    @classmethod
    def from_dict(cls, data):
        """Create an Episode from the dict returned by the API."""
        return cls(
            id=data["id"],
            name=data["name"],
            code=data["episode"],
            character_urls=data["characters"],
        )


class Character:
    # attribute names - single source of truth for code (and tests) that refers to them by name
    ID = "id"
    NAME = "name"
    STATUS = "status"
    SPECIES = "species"
    LOCATION = "location"
    IMAGE_URL = "image_url"

    # possible values of the status attribute
    STATUS_ALIVE = "Alive"
    STATUS_DEAD = "Dead"
    STATUS_UNKNOWN = "unknown"
    VALID_STATUSES = (STATUS_ALIVE, STATUS_DEAD, STATUS_UNKNOWN)

    def __init__(self, id, name, status, species, location, image_url):
        self.id = id
        self.name = name
        self.status = status
        self.species = species
        self.location = location
        self.image_url = image_url

    @classmethod
    def from_dict(cls, data):
        """Create a Character from the dict returned by the API."""
        return cls(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            species=data["species"],
            location=data["location"]["name"],
            image_url=data["image"],
        )

    def introduction(self):
        """Return a short human-readable introduction of the character."""
        if self.status == self.STATUS_ALIVE:
            status_text = "is alive"
        elif self.status == self.STATUS_DEAD:
            status_text = "is dead"
        else:
            status_text = "has an unknown status"

        return (
            f"Meet {self.name} (ID {self.id}), a {self.species} who {status_text}. "
            f"Last known location: {self.location}. "
            f"Picture: {self.image_url}"
        )

    def __str__(self):
        return (
            f"ID:       {self.id}\n"
            f"Name:     {self.name}\n"
            f"Status:   {self.status}\n"
            f"Species:  {self.species}\n"
            f"Location: {self.location}\n"
            f"Image:    {self.image_url}"
        )
