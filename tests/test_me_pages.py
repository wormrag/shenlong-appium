import pytest
from pages.home_page import HomePage
from pages.me_device_mgmt_page import MeDeviceMgmtPage
from pages.me_order_history_page import MeOrderHistoryPage
from pages.me_about_page import MeAboutPage


@pytest.mark.smoke
def test_me_device_mgmt(driver, logged_in):
    home = HomePage(driver)
    home.goto_me()
    # 进入设备管理
    from pages.me_page import MePage
    me = MePage(driver)
    me.ensure_visible_by_text("设备管理")
    me.tap_device_management()
    page = MeDeviceMgmtPage(driver)
    assert page.is_loaded()
    assert page.has_current_device()


def test_me_order_history(driver, logged_in):
    home = HomePage(driver)
    home.goto_me()
    from pages.me_page import MePage
    me = MePage(driver)
    me.ensure_visible_by_text("购买记录")
    me.tap_order_history()
    page = MeOrderHistoryPage(driver)
    assert page.is_loaded()


def test_me_about(driver, logged_in):
    home = HomePage(driver)
    home.goto_me()
    from pages.me_page import MePage
    me = MePage(driver)
    me.ensure_visible_by_text("关于我们")
    me.tap_about()
    page = MeAboutPage(driver)
    assert page.is_loaded()

