"""
支付与第三方收银台页面对象（以“拉起到微信/支付宝页面”为目标，不做真实支付）。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class PayPage(BasePage):
	# 会员页内的支付方式入口（待你提供真实会员页 CSV 后可改为更稳的 id）
	OPT_ALIPAY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("支付宝")')
	OPT_WECHAT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("微信")')

	# 第三方包名
	PKG_ALIPAY = "com.eg.android.AlipayGphone"
	PKG_WECHAT = "com.tencent.mm"


	def launch_wechat_pay(self) -> bool:
		"""点击“微信”并等待切到微信前台（含弹窗处理）。"""
		self.handle_common_dialogs()
		clicked = self.click_by_text_or_desc(["微信", "WeChat"])
		return (clicked and self.wait_for_package(self.PKG_WECHAT))

	def launch_alipay(self) -> bool:
		"""点击“支付宝”并等待切到支付宝前台（含弹窗处理）。"""
		self.handle_common_dialogs()
		clicked = self.click_by_text_or_desc(["支付宝", "Alipay"])
		return (clicked and self.wait_for_package(self.PKG_ALIPAY))


