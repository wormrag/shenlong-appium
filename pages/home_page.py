"""
首页与底部导航页面对象。

职责：封装底部 Tab 切换、连接与断开等常见操作，
用例层仅需调用这些方法即可。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class HomePage(BasePage):
	# 底部导航（根据你截图：三个 tab 的 content-desc 分别包含 “加速/购买/我的”）
	TAB_HOME = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("加速")')
	TAB_VIP = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("购买")')
	TAB_ME = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("我的")')

	# 中间的大按钮：文案“点击连接/断开连接”可能在 Button 的子节点上
	# 定义多种候选定位，按顺序尝试
	BTN_CONNECT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("点击连接")')
	BTN_CONNECT_DESC = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("点击连接")')
	BTN_CONNECT_BUTTON = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.Button").clickable(true)')

	TXT_CONNECTED = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("已连接")')
	BTN_DISCONNECT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("断开")')
	BTN_DISCONNECT_DESC = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("断开")')

	def goto_home(self):
		"""切换到底部“首页”标签。若存在多个候选定位将依次尝试。"""
		self.click_first_available([
			self.TAB_HOME,
			# 兜底：文本版“首页”，部分 ROM 不展示 content-desc
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("首页")')
		])

	def goto_vip(self):
		"""切换到底部“会员”标签（多候选兜底：会员/购买/VIP）。"""
		if self.click_by_text_or_desc(["会员", "购买", "VIP"], per_locator_timeout=3):
			return
		self.click_first_available([
			self.TAB_VIP,
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("会员")'),
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("购买")')
		], per_locator_timeout=3)

	def goto_me(self):
		"""切换到底部“我的”标签（多候选兜底：我的/个人/账号）。"""
		if self.click_by_text_or_desc(["我的", "个人", "账号"], per_locator_timeout=3):
			return
		self.click_first_available([
			self.TAB_ME,
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("我的")')
		], per_locator_timeout=3)

	def connect(self):
		"""点击首页“点击连接”按钮（多候选兜底，兼容 Flutter），并等待进入连接态。"""
		self.handle_common_dialogs()
		if not self.click_by_text_or_desc(["点击连接"], per_locator_timeout=3):
			self.click_clickable_button(per_locator_timeout=3)
		self.wait_until_connected()

	def is_connected(self) -> bool:
		"""判断是否处于连接状态（通过已连接文案或断开按钮）。"""
		return self.exists(self.TXT_CONNECTED) or self.exists(self.BTN_DISCONNECT) or self.exists(self.BTN_DISCONNECT_DESC)

	def disconnect_if_connected(self):
		"""若已连接则执行断开操作（多候选兜底）。"""
		if self.is_connected():
			self.click_first_available([
				self.BTN_DISCONNECT,
				self.BTN_DISCONNECT_DESC,
				(AppiumBy.XPATH, '//*[contains(@text, "断开")]')
			])
			self.wait_until_disconnected()

	def wait_until_connected(self, timeout: int = 12) -> bool:
		"""等待进入连接态。"""
		end = __import__('time').time() + timeout
		while __import__('time').time() < end:
			if self.is_connected():
				return True
			self.handle_common_dialogs()
			__import__('time').sleep(0.5)
		return False

	def wait_until_disconnected(self, timeout: int = 8) -> bool:
		end = __import__('time').time() + timeout
		while __import__('time').time() < end:
			if not self.is_connected():
				return True
			__import__('time').sleep(0.5)
		return False


