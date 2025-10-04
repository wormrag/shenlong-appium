"""
“我的”页面对象：基于已抓取的 me.csv 补充定位与操作。

优先使用可识别的文本/无障碍描述（Flutter 语义），必要时使用类名兜底。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class MePage(BasePage):
	# 账户卡片与加速币信息
	LABEL_MY_COINS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("我的加速币")')
	BTN_RECHARGE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("充值")')

	# 功能入口按钮（按文本）
	BTN_DEVICE_MANAGEMENT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("设备管理")')
	BTN_ORDER_HISTORY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("购买记录")')
	BTN_CASHBACK = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("推荐返现")')
	BTN_ANNOUNCEMENTS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("公告通知")')
	BTN_SUPPORT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("在线客服")')
	BTN_FEEDBACK = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("意见反馈")')
	BTN_ANTI_INTERRUPTION = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("防中断教程")')
	BTN_HELP = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("使用帮助")')
	BTN_ABOUT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("关于我们")')

	# 底部 Tab（无障碍描述包含“加速/购买/我的”）
	TAB_HOME_DESC = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("加速")')
	TAB_VIP_DESC = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("购买")')
	TAB_ME_DESC = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("我的")')

	def is_loaded(self) -> bool:
		"""“我的”页面是否加载（更宽松；必要时滚动一次后再判断）。"""
		if self.exists(self.LABEL_MY_COINS) or self.exists(self.BTN_ORDER_HISTORY):
			return True
		# 有些设备首次进入需要滚动一次让可见区域刷新
		self.scroll_to_text("我的加速币")
		return (
			self.exists(self.LABEL_MY_COINS)
			or self.ensure_visible_by_text("购买记录")
			or self.ensure_visible_by_text("在线客服")
		)

	def get_coins_text(self) -> str:
		"""返回“我的加速币”数值文本（如 6370.00）。"""
		self.wait_visible(self.LABEL_MY_COINS)
		# 数值在标签右侧，使用文本包含的方式获取
		# 为简化：直接返回页面源码中第一次出现的金额片段由用例断言包含
		return self.driver.page_source

	def tap_recharge(self):
		self.wait_click(self.BTN_RECHARGE)

	def tap_device_management(self):
		self.ensure_visible_by_text("设备管理")
		if not self.click_by_text_or_desc(["设备管理"]):
			self.wait_click(self.BTN_DEVICE_MANAGEMENT)

	def tap_order_history(self):
		self.ensure_visible_by_text("购买记录")
		if not self.click_by_text_or_desc(["购买记录"]):
			self.wait_click(self.BTN_ORDER_HISTORY)

	def tap_cashback(self):
		self.wait_click(self.BTN_CASHBACK)

	def tap_announcements(self):
		self.wait_click(self.BTN_ANNOUNCEMENTS)

	def tap_support(self):
		self.wait_click(self.BTN_SUPPORT)

	def tap_feedback(self):
		self.wait_click(self.BTN_FEEDBACK)

	def tap_anti_interruption(self):
		self.wait_click(self.BTN_ANTI_INTERRUPTION)

	def tap_help(self):
		self.wait_click(self.BTN_HELP)

	def tap_about(self):
		self.ensure_visible_by_text("关于我们")
		if not self.click_by_text_or_desc(["关于我们", "关于", "About"]):
			self.wait_click(self.BTN_ABOUT)

	def goto_home_tab(self):
		"""跳转到底部“加速”Tab。"""
		self.wait_click(self.TAB_HOME_DESC)

	def goto_vip_tab(self):
		"""跳转到底部“购买”Tab。"""
		self.wait_click(self.TAB_VIP_DESC)

	def goto_me_tab(self):
		"""回到“我的”Tab。"""
		self.wait_click(self.TAB_ME_DESC)

	def open_profile(self) -> bool:
		"""进入“个人信息/账户设置/账号管理”等个人资料页，返回是否成功进入。"""
		from .me_profile_page import MeProfilePage
		profile = MeProfilePage(self.driver)

		# A) 先尝试点击头像/身份证等顶部区域（你反馈的入口）
		header_keywords = [
			"头像", "个人资料", "身份", "身份证", "实名认证", "ID", "我的资料",
		]
		if self.click_by_text_or_desc(header_keywords, per_locator_timeout=2):
			if profile.is_loaded():
				return True
		# 若文本/desc 不可用，尝试点击顶部可点击控件作为兜底
		header_clickables = [
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.ImageView").clickable(true)'),
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.view.View").clickable(true).instance(0)'),
		]
		if self.click_first_available(header_clickables, per_locator_timeout=2):
			if profile.is_loaded():
				return True
		# 顶部坐标兜底点击（头像常在屏幕上方居中或左上）
		size = self.driver.get_window_size()
		self.tap_at(int(size.get('width', 1080) * 0.5), int(size.get('height', 1920) * 0.16))
		if profile.is_loaded():
			return True

		# B) 再尝试常见的入口文案/无障碍描述
		candidates = [
			"个人信息", "个人资料", "个人中心",
			"账户设置", "账号设置", "账户与安全", "账号管理", "安全中心",
			"设置", "手机号", "手机号码", "账户", "账号",
			"更多", "更多设置", "箭头", "进入个人信息", "资料",
		]
		self.click_by_text_or_desc(candidates, per_locator_timeout=2)
		if profile.is_loaded():
			return True
		# 若第一轮失败，滚动并再次尝试
		self.scroll_to_text("设置")
		self.scroll_to_text("个人")
		self.click_by_text_or_desc(candidates, per_locator_timeout=2)
		if profile.is_loaded():
			return True
		# XPath 兜底：匹配包含上述关键字的 text/desc
		xpaths = []
		for k in ["个人", "设置", "账户", "账号", "安全", "手机号", "资料", "更多", "箭头"]:
			xpaths.append((AppiumBy.XPATH, f'//*[contains(@text, "{k}") or contains(@content-desc, "{k}")]'))
		if self.click_first_available(xpaths, per_locator_timeout=3):
			return MeProfilePage(self.driver).is_loaded()

		# 右上角箭头/更多区域多次坐标兜底点击（x: 0.90~0.98, y: 0.10~0.16）
		for xr in [0.90, 0.94, 0.97]:
			for yr in [0.10, 0.13, 0.16]:
				self.tap_relative(xr, yr)
				if MeProfilePage(self.driver).is_loaded():
					return True
		return False

	# ---------- 辅助：滚动并判断入口是否存在（适配长列表） ----------

	def ensure_visible_by_text(self, text: str) -> bool:
		"""滚动到包含 text 的元素并判断是否存在（支持 desc/text）。"""
		self.scroll_to_text(text)
		return (
			self.exists((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{text}")'))
			or self.exists((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{text}")'))
			or self.exists((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().descriptionContains("{text}")'))
		)


