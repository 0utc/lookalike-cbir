import pytest

from b7_prepare_queries import parse_name


def test_parse_valid_names():
    assert parse_name("shoes-1-phone") == ("shoes", 1, "phone")
    assert parse_name("wall_art-12-camera") == ("wall_art", 12, "camera")


@pytest.mark.parametrize("bad", ["shoes-1", "toys-1-phone", "shoes-a-phone", "shoes-1-scan"])
def test_parse_invalid_names(bad):
    with pytest.raises(ValueError):
        parse_name(bad)