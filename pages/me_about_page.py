"""
“关于我们”页面对象：依据 dumps/me_about.csv。
包含“隐私政策”“服务条款”“检查更新”等入口。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class MeAboutPage(BasePage):
	TITLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("关于我们")')
	BTN_PRIVACY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("隐私政策")')
	BTN_TERMS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("服务条款")')
	BTN_CHECK_UPDATE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("检查更新")')

	def is_loaded(self) -> bool:
		return self.exists(self.TITLE)

	def open_privacy(self):
		self.wait_click(self.BTN_PRIVACY)

	def open_terms(self):
		self.wait_click(self.BTN_TERMS)

	def check_update(self):
		self.wait_click(self.BTN_CHECK_UPDATE)


