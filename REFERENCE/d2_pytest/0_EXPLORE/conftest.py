# [conftest.py]
import pytest


class Fixtures:
    @pytest.fixture(scope="session")
    def harvest(self):
        return None

    @pytest.fixture(scope="session")
    def transport(self, harvest):
        return "ssh"

    @pytest.fixture(scope="session")
    def device(self):
        return "harvest"



# [test.py]
def test__1(harvest):
    assert harvest is None
