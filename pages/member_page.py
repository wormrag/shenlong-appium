"""
会员购买页面对象：封装套餐卡片检测与进入支付方式选择的操作。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class MemberPage(BasePage):
	# 由于 vip.csv 在未登录时抓到的是登录页，这里先按“连接页布局”兜底：
	# 当进入会员页失败时，允许使用底部“购买”Tab 识别。
	TAB_VIP_DESC = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("购买")')

	# 典型文案（等你提供真实会员页 CSV 后再细化）
	BTN_BUY_NOW = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("立即购买")')
	CARD_ANY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("会员")')
	PAY_ALIPAY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("支付宝")')
	PAY_WECHAT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("微信")')

	def has_any_plan(self) -> bool:
		"""页面上是否出现任意套餐卡片。"""
		return self.exists(self.CARD_ANY)

	def open_purchase(self):
		"""点击“立即购买”进入支付方式选择。"""
		self.wait_click(self.BTN_BUY_NOW)

	def pay_options_visible(self) -> bool:
		"""支付宝与微信支付选项是否都可见。"""
		return self.exists(self.PAY_ALIPAY) and self.exists(self.PAY_WECHAT)


