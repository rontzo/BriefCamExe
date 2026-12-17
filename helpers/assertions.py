"""Generic, reusable assertions. They know nothing about any specific domain object."""
from components.rick_and_morty.logger import logger


class Assertions:
    @staticmethod
    def assert_is_instance(obj, expected_type):
        logger.info(f"CHECK is_instance: {expected_type.__name__}")
        assert isinstance(obj, expected_type), f"Expected {expected_type.__name__}, got {type(obj).__name__}"

    @staticmethod
    def assert_equal(actual, expected, what="value"):
        logger.info(f"CHECK equal: {what}")
        assert actual == expected, f"Expected {what} {expected!r}, got {actual!r}"

    @staticmethod
    def assert_in(value, allowed, what="value"):
        logger.info(f"CHECK in: {what}")
        assert value in allowed, f"Invalid {what} '{value}', expected one of {allowed}"

    @staticmethod
    def assert_attribute_present(obj, attribute):
        """The attribute exists and is neither None nor an empty string."""
        logger.info(f"CHECK attribute_present: {attribute}")
        assert hasattr(obj, attribute), f"{type(obj).__name__} is missing attribute '{attribute}'"
        value = getattr(obj, attribute)
        assert value is not None, f"Attribute '{attribute}' is None"
        assert value != "", f"Attribute '{attribute}' is empty"

    @staticmethod
    def assert_attribute_type(obj, attribute, expected_type):
        logger.info(f"CHECK attribute_type: {attribute} is {expected_type.__name__}")
        value = getattr(obj, attribute)
        assert isinstance(value, expected_type), (
            f"{attribute} should be {expected_type.__name__}, got {type(value).__name__}"
        )

    @staticmethod
    def assert_starts_with(text, prefix, what="text"):
        logger.info(f"CHECK starts_with: {what}")
        assert text.startswith(prefix), f"{what} does not start with {prefix!r}: {text}"

    @staticmethod
    def assert_ends_with(text, suffixes, what="text"):
        logger.info(f"CHECK ends_with: {what}")
        assert text.endswith(suffixes), f"{what} does not end with {suffixes!r}: {text}"
