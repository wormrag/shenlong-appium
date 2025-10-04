"""
测试基座：负责创建/销毁 Appium 会话与读取运行期配置。

要点：
- 使用 pytest session 级 fixture 复用同一条驱动会话，提升执行效率；
- 通过环境变量覆盖 capabilities，便于不同环境与设备切换；
- 在 Appium 未启动时主动 skip，避免开发阶段误报失败。
"""
import os
import socket
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.me_page import MePage
from pages.me_profile_page import MeProfilePage
from utils.data_loader import load_yaml


def _is_port_open(host: str, port: int, timeout: float = 1.0) -> bool:
	"""快速探测端口是否可连，用于判断 Appium 服务是否已启动。"""
	try:
		sock = socket.create_connection((host, port), timeout=timeout)
		sock.close()
		return True
	except OSError:
		return False


def _env(name: str, default: str) -> str:
	"""读取环境变量，不存在则返回默认值。"""
	val = os.environ.get(name)
	return val if val is not None else default


@pytest.fixture(scope="session")
def server_url() -> str:
	"""Appium 服务器地址，默认 http://127.0.0.1:4723，可用 APPIUM_SERVER_URL 覆盖。"""
	return _env("APPIUM_SERVER_URL", "http://127.0.0.1:4723")


@pytest.fixture(scope="session")
def android_caps() -> dict:
	"""构造 Android capabilities；支持用环境变量覆盖关键字段。

	优先级：ANDROID_APP_PATH > 包名/Activity 组合。
	"""
	app = os.environ.get("ANDROID_APP_PATH")
	package = _env("ANDROID_APP_PACKAGE", "com.xiaobei.shenlongip")
	activity = _env("ANDROID_APP_ACTIVITY", ".MainActivity")
	app_wait = _env("ANDROID_APP_WAIT_ACTIVITY", "*")
	udid = os.environ.get("ANDROID_UDID")
	return {
		"platformName": "Android",
		"appium:automationName": "UiAutomator2",
		**({"appium:app": app} if app else {"appium:appPackage": package, "appium:appActivity": activity}),
		**({"appium:udid": udid} if udid else {}),
		"appium:noReset": True,
		"appium:appWaitActivity": app_wait,
		"appium:ignoreHiddenApiPolicyError": True,
		"appium:skipDeviceInitialization": True,
		"appium:autoGrantPermissions": True,
	}


@pytest.fixture(scope="session")
def driver(server_url: str, android_caps: dict):
	"""创建并复用一条 Appium 驱动会话。

	若探测到服务器端口未开放，则跳过整套测试，避免误报失败。
	"""
	from urllib.parse import urlparse
	url = urlparse(server_url)
	if not _is_port_open(url.hostname or "127.0.0.1", int(url.port or 4723)):
		pytest.skip(f"Appium server not available at {server_url}")

	# 使用 Appium v3 Options API 兼容 selenium 4
	options = UiAutomator2Options().load_capabilities(android_caps)
	try:
		drv = webdriver.Remote(server_url, options=options)
	except Exception as exc:
		pytest.skip(f"Cannot create Appium session: {exc}")
	yield drv
	drv.quit()


# -------------------- CLI 选项：仅用于“抓取当前页面”用例 --------------------
def pytest_addoption(parser):
	parser.addoption("--dump-name", action="store", default=None, help="name prefix for dumps")


@pytest.fixture(scope="session")
def dump_name_option(request):
	return request.config.getoption("--dump-name")


# -------------------- 登录/登出辅助 --------------------

def _env(name: str, default: str) -> str:
    val = os.environ.get(name)
    return val if val is not None else default


@pytest.fixture(scope="function")
def logged_in(driver):
    """确保已登录；如果未提供 TEST_PHONE/TEST_CODE，将跳过标记为 login 的用例。

    登出：用例结束后尽力执行退出登录，若流程变化则忽略错误。
    """
    # 优先环境变量，其次 data/users.yaml 第一条
    phone = os.environ.get("TEST_PHONE")
    code = os.environ.get("TEST_CODE")
    if not (phone and code):
        try:
            cfg = load_yaml("data/users.yaml")
            first = (cfg.get("sandbox_accounts") or [])[0]
            phone = first.get("phone") if first else phone
            code = first.get("code") if first else code
        except Exception:
            pass

    home = HomePage(driver)
    home.goto_me()

    # 简单判断是否在登录页入口（未登录）
    login = LoginPage(driver)
    if login.exists(login.ENTRY_LOGIN):
        if not (phone and code):
            pytest.skip("登录数据缺失（环境变量或 data/users.yaml），跳过需要登录的用例")
        login.open_login()
        if login.exists(login.BTN_SWITCH_CODE):
            login.tap_switch_code()
        login.enter_phone(phone)
        login.enter_password_or_code(code)
        login.tap_login()

    # 已登录后继续执行用例
    yield

    # 尝试退出登录（最佳努力）
    try:
        home.goto_me()
        # 多候选进入个人信息页
        me = MePage(driver)
        # 点击包含“手机号”或“个人信息/账户”等入口
        me.click_by_text_or_desc(["个人信息", "账户", "手机号"])
        profile = MeProfilePage(driver)
        if profile.exists(profile.BTN_LOGOUT):
            profile.tap_logout()
    except Exception:
        pass


