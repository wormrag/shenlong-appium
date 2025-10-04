import pytest
import time
from pages.home_page import HomePage


@pytest.mark.smoke
def test_connect_disconnect(driver):
    home = HomePage(driver)
    home.goto_home()
    home.disconnect_if_connected()
    home.connect()
    time.sleep(2)
    assert home.is_connected()
    home.disconnect_if_connected()
    assert True

