import pytest
from pages.home_page import HomePage
from pages.login_page import LoginPage


@pytest.mark.smoke
def test_login_and_logout(driver, logged_in):
    # 前置 fixture 已完成登录；验证“我的”页不再显示登录入口
    home = HomePage(driver)
    # 若已在登录页则无需跳“我的”
    login = LoginPage(driver)
    if not login.on_login_page():
        home.goto_me()
    assert not login.exists(login.ENTRY_LOGIN)


def test_password_login_flow(driver):
    # 从数据文件读取第一条账号
    from utils.data_loader import load_yaml
    cfg = load_yaml("data/users.yaml")
    user = (cfg.get("sandbox_accounts") or [])[0]
    phone = user.get("phone")
    password = user.get("password") or ""
    if not (phone and password):
        pytest.skip("password 缺失，跳过密码登录用例")

    home = HomePage(driver)
    home.goto_me()
    login = LoginPage(driver)
    # 若已登录，直接清数据强制回到未登录态，避免依赖“个人信息”入口
    if not login.exists(login.ENTRY_LOGIN):
        import os, time
        pkg = os.environ.get("ANDROID_APP_PACKAGE", "com.xiaobei.shenlongip")
        try:
            driver.execute_script("mobile: shell", {"command": "pm", "args": ["clear", pkg]})
        except Exception:
            pass
        try:
            driver.activate_app(pkg)
        except Exception:
            pass
        time.sleep(2)
        home = HomePage(driver)
        home.goto_me()
    login.open_login()
    login.login_with_password(phone, password)
    # 若登录失败或卡住，保存现场供排查
    try:
        login.save_debug("login_failed")
    except Exception:
        pass

