"""
“设备管理”页面对象：依据 dumps/me_device_mgmt.csv。
包含标题“设备管理”、WebView 列表以及“当前设备”等信息。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class MeDeviceMgmtPage(BasePage):
	TITLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("设备管理")')
	WEBVIEW = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.webkit.WebView")')
	LABEL_CURRENT_DEVICE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("当前设备")')
	LABEL_CONN_COUNT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("当前连接数量")')
	LABEL_DEVICE_ADDR = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("设备地址")')
	LABEL_CONN_TIME = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("连接时间")')

	def is_loaded(self) -> bool:
		return self.exists(self.TITLE) or self.exists(self.WEBVIEW)

	def has_current_device(self) -> bool:
		"""是否存在设备相关信息（更宽松判断）。"""
		return (
			self.exists(self.LABEL_CURRENT_DEVICE)
			or self.exists(self.LABEL_CONN_COUNT)
			or self.exists(self.LABEL_DEVICE_ADDR)
			or self.exists(self.LABEL_CONN_TIME)
		)


