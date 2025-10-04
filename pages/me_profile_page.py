"""
“个人信息/账户设置”页面对象（来自 dumps/me.csv 抓取）：
包含：手机号、绑定微信、绑定QQ、修改密码、注销账号、退出登录。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class MeProfilePage(BasePage):
	TITLE_PROFILE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("个人信息")')
	ROW_BIND_WECHAT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("绑定微信")')
	ROW_BIND_QQ = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("绑定QQ")')
	ROW_CHANGE_PWD = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("修改密码")')
	ROW_DELETE_ACCOUNT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().description("注销账号")')
	BTN_LOGOUT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("退出登录")')

	PROFILE_TITLE_ALIASES = [
		"个人信息", "个人资料", "账户设置", "账号设置", "账号与安全", "账号管理", "安全中心",
		"手机号", "手机号码", "绑定微信", "绑定QQ", "修改密码", "注销账号",
	]

	def is_loaded(self) -> bool:
		# 典型元素或标题别名任一存在即认为已进入
		if self.exists(self.TITLE_PROFILE) or self.exists(self.BTN_LOGOUT):
			return True
		if self.exists(self.ROW_CHANGE_PWD) or self.exists(self.ROW_BIND_WECHAT) or self.exists(self.ROW_BIND_QQ):
			return True
		for t in self.PROFILE_TITLE_ALIASES:
			if self.exists((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{t}")')):
				return True
			if self.exists((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().descriptionContains("{t}")')):
				return True
		return False

	def tap_logout(self):
		"""点击退出登录，尽量兼容不同文案与布局。"""
		# 先处理可能遮挡的弹窗
		self.handle_common_dialogs()
		# 第一轮直接尝试
		keywords = [
			"退出登录", "退出", "退出账号", "退出账户", "退出当前账号",
			"注销账号", "注销", "登出", "Sign out", "Log out",
		]
		if self.click_any_by_texts(keywords, per_locator_timeout=2):
			return
		# 滚动后再试两轮
		self.scroll_to_text("退出") or self.scroll_to_text("注销")
		self.swipe_up(times=2)
		if self.click_any_by_texts(keywords, per_locator_timeout=2):
			return
		# XPath 兜底（兼容不可见但可点元素的父级点击）
		xpaths = []
		for k in ["退出", "注销", "登出", "Sign out", "Log out"]:
			xpaths.append((AppiumBy.XPATH, f'//*[contains(@text, "{k}") or contains(@content-desc, "{k}")]'))
		if self.click_first_available(xpaths, per_locator_timeout=3):
			return
		# 最后保底
		self.wait_click(self.BTN_LOGOUT)

	def tap_change_password(self):
		self.wait_click(self.ROW_CHANGE_PWD)

	def tap_delete_account(self):
		self.wait_click(self.ROW_DELETE_ACCOUNT)

	def tap_bind_wechat(self):
		self.wait_click(self.ROW_BIND_WECHAT)

	def tap_bind_qq(self):
		self.wait_click(self.ROW_BIND_QQ)


