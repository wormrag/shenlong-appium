import pytest
from pages.home_page import HomePage
from pages.member_page import MemberPage
from pages.pay_page import PayPage


@pytest.mark.pay
def test_pay_options_visible(driver, logged_in):
    home = HomePage(driver)
    home.goto_vip()
    member = MemberPage(driver)
    # 购买入口或任意会员文案存在
    assert member.has_any_plan() or member.exists(member.BTN_BUY_NOW)


@pytest.mark.pay
def test_launch_wechat_and_alipay(driver, logged_in):
    home = HomePage(driver)
    home.goto_vip()
    member = MemberPage(driver)
    # 尝试进入支付选择（若直接可见也无妨）
    if member.exists(member.BTN_BUY_NOW):
        member.open_purchase()

    pay = PayPage(driver)
    # 微信
    if pay.launch_wechat_pay():
        driver.back()
        assert pay.wait_for_package("com.xiaobei.shenlong")
    # 支付宝
    if pay.launch_alipay():
        driver.back()
        assert pay.wait_for_package("com.xiaobei.shenlong")

