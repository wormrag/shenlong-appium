"""
“购买记录”页面对象：该页为 WebView/Hybrid 结构，暂以文本/视图存在性为加载完成依据。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class MeOrderHistoryPage(BasePage):
	TITLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("购买记录")')
	WEBVIEW = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.webkit.WebView")')

	def is_loaded(self) -> bool:
		return self.exists(self.TITLE) or self.exists(self.WEBVIEW)


