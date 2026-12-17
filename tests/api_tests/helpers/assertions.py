"""Reusable assertions. Tests call these instead of repeating the same asserts."""
from components.rick_and_morty import Character
from components.rick_and_morty.api_helper import EMPTY_CHARACTER_DATA
from components.rick_and_morty.logger import logger


class CharacterAssertions:
    REQUIRED_ATTRIBUTES = ("id", "name", "status", "species", "location", "image_url")
    STRING_ATTRIBUTES = ("name", "status", "species", "location", "image_url")
    VALID_STATUSES = ("Alive", "Dead", "unknown")
    IMAGE_EXTENSIONS = (".jpeg", ".jpg", ".png")

    @staticmethod
    def assert_is_character(obj):
        logger.info("CHECK is_character")
        assert isinstance(obj, Character), f"Expected Character, got {type(obj).__name__}"

    @classmethod
    def assert_attribute_present(cls, character, attribute):
        logger.info(f"CHECK attribute_present: {attribute}")
        assert hasattr(character, attribute), f"Character is missing attribute '{attribute}'"
        value = getattr(character, attribute)
        assert value is not None, f"Attribute '{attribute}' is None"
        assert value != "", f"Attribute '{attribute}' is empty"

    @classmethod
    def assert_has_required_attributes(cls, character):
        logger.info("CHECK has_required_attributes")
        for attribute in cls.REQUIRED_ATTRIBUTES:
            cls.assert_attribute_present(character, attribute)

    @classmethod
    def assert_attribute_types(cls, character):
        logger.info("CHECK attribute_types")
        assert isinstance(character.id, int), f"id should be int, got {type(character.id).__name__}"
        for attribute in cls.STRING_ATTRIBUTES:
            value = getattr(character, attribute)
            assert isinstance(value, str), f"{attribute} should be str, got {type(value).__name__}"

    @classmethod
    def assert_valid_status(cls, character):
        logger.info("CHECK valid_status")
        assert character.status in cls.VALID_STATUSES, (
            f"Invalid status '{character.status}', expected one of {cls.VALID_STATUSES}"
        )

    @classmethod
    def assert_valid_image_url(cls, character):
        logger.info("CHECK valid_image_url")
        url = character.image_url
        assert url.startswith("https://"), f"Image URL is not https: {url}"
        assert url.endswith(cls.IMAGE_EXTENSIONS), f"Image URL has no image extension: {url}"

    @staticmethod
    def assert_is_character_with(character, id, name):
        logger.info("CHECK is_character_with")
        assert character.id == id, f"Expected id {id}, got {character.id}"
        assert character.name == name, f"Expected name '{name}', got '{character.name}'"

    @classmethod
    def assert_valid_character(cls, character):
        """Run every generic check at once."""
        logger.info("CHECK valid_character")
        cls.assert_is_character(character)
        cls.assert_has_required_attributes(character)
        cls.assert_attribute_types(character)
        cls.assert_valid_status(character)
        cls.assert_valid_image_url(character)

    @classmethod
    def assert_non_valid_character(cls, character):
        """Validate the empty Character returned when the API says 'not found' (404)."""
        logger.info("CHECK non_valid_character")
        cls.assert_is_character(character)
        expected = Character.from_dict(EMPTY_CHARACTER_DATA)  # single definition of "empty"
        for attribute in cls.REQUIRED_ATTRIBUTES:
            actual = getattr(character, attribute)
            wanted = getattr(expected, attribute)
            assert actual == wanted, (
                f"Empty character should have {attribute}={wanted!r}, got {actual!r}"
            )
