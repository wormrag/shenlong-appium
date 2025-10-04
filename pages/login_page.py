"""
登录页面对象：封装“进入登录页、输入手机号并发送验证码”等操作。
"""
from appium.webdriver.common.appiumby import AppiumBy
from .base_page import BasePage


class LoginPage(BasePage):
	# 入口（“我的”页里的 登录/注册），如果直接进登录页则无需点击
	ENTRY_LOGIN = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("登录/注册")')

	# 根据 home.csv，可见两个 EditText（手机号、密码/验证码），以及多个按钮文案
	INPUT_PHONE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.EditText").instance(0)')
	INPUT_PWD_OR_CODE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.EditText").instance(1)')

	BTN_FORGOT = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("忘记密码")')
	BTN_SWITCH_CODE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("验证码登录")')
	BTN_SWITCH_PASSWORD = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("密码登录")')
	BTN_LOGIN = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("登录")')

	LINK_TERMS = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("用户服务条款")')
	LINK_PRIVACY = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("隐私政策")')

	def open_login(self):
		"""进入登录页：若已在登录页则直接返回，否则点击“登录/注册/登录”入口。"""
		if self.on_login_page():
			return
		if not self.click_by_text_or_desc(["登录/注册", "登录"]):
			self.wait_click(self.ENTRY_LOGIN)

	def _ensure_password_mode(self):
		"""若当前处于验证码模式，则切换到密码登录。"""
		# 若能看到“密码登录”按钮则点击切换
		if self.click_by_text_or_desc(["密码登录", "使用密码登录", "密码"], per_locator_timeout=1):
			return
		# 有的页面只有“验证码登录”显示，反之亦然；若看见“验证码登录”，说明当前已是密码模式
		pass

	def _find_phone_field(self):
		candidates = [
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("手机")'),
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("手机")'),
			(AppiumBy.XPATH, "//android.widget.EditText[@text='请输入手机号']"),
			(self.INPUT_PHONE[0], self.INPUT_PHONE[1]),
			(AppiumBy.XPATH, '//android.widget.EditText[1]'),
		]
		for c in candidates:
			try:
				return self.wait.until(EC.visibility_of_element_located(c))
			except Exception:
				continue
		# 兜底：取第一个 EditText
		els = self.driver.find_elements(AppiumBy.CLASS_NAME, 'android.widget.EditText')
		return els[0] if els else None

	def _find_pwd_field(self):
		candidates = [
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("密码")'),
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().descriptionContains("密码")'),
			(AppiumBy.XPATH, "//android.widget.EditText[@text='请输入密码']"),
			(self.INPUT_PWD_OR_CODE[0], self.INPUT_PWD_OR_CODE[1]),
			(AppiumBy.XPATH, '//android.widget.EditText[2]'),
		]
		for c in candidates:
			try:
				return self.wait.until(EC.visibility_of_element_located(c))
			except Exception:
				continue
		# 兜底：取第二个 EditText
		els = self.driver.find_elements(AppiumBy.CLASS_NAME, 'android.widget.EditText')
		return els[1] if len(els) > 1 else (els[0] if els else None)

	def on_login_page(self) -> bool:
		"""判断是否处于登录页（手机号输入框与“登录”按钮可见）。"""
		return self.exists(self.INPUT_PHONE) and self.exists(self.BTN_LOGIN)

	def enter_phone(self, phone: str):
		el = self._find_phone_field()
		assert el is not None, "未找到手机号输入框"
		try:
			el.clear()
		except Exception:
			pass
		el.click()
		try:
			el.send_keys(phone)
		except Exception:
			pass
		# 若仍无输入，尝试点击靠上的输入区域坐标一次
		if not phone or phone not in (el.text or ""):
			self.tap_relative(0.5, 0.35)
			try:
				el.send_keys(phone)
			except Exception:
				pass
		# 最后兜底：使用 set_value 直写
		try:
			if phone not in (el.text or ""):
				el.set_value(phone)
		except Exception:
			pass

	def enter_password_or_code(self, value: str):
		el = self._find_pwd_field()
		assert el is not None, "未找到密码/验证码输入框"
		try:
			el.clear()
		except Exception:
			pass
		el.click()
		try:
			el.send_keys(value)
		except Exception:
			pass
		# 若仍无输入，尝试点击偏下的输入区域坐标一次
		if not value or value not in (el.text or ""):
			self.tap_relative(0.5, 0.47)
			try:
				el.send_keys(value)
			except Exception:
				pass
		# 最后兜底：使用 set_value 直写
		try:
			if value not in (el.text or ""):
				el.set_value(value)
		except Exception:
			pass

	def login_with_password(self, phone: str, password: str):
		self._ensure_password_mode()
		self.handle_common_dialogs()
		# 1) 常规输入
		exception = None
		try:
			self.enter_phone(phone)
			self.enter_password_or_code(password)
		except Exception as exc:
			exception = exc
		# 2) 兜底：直接按索引获取两个 EditText 再输入一次
		try:
			els = self.driver.find_elements(AppiumBy.CLASS_NAME, 'android.widget.EditText')
			if len(els) >= 1:
				try:
					els[0].click(); els[0].clear(); els[0].send_keys(phone)
				except Exception:
					pass
			if len(els) >= 2:
				try:
					els[1].click(); els[1].clear(); els[1].send_keys(password)
				except Exception:
					pass
		except Exception:
			pass
		self.tap_login()
		# 失败时自动保存现场，便于排查
		try:
			self.handle_common_dialogs()
		except Exception:
			pass

	def login_with_code(self, phone: str, code: str):
		# 若在密码页，先切换到验证码登录
		if self.exists(self.BTN_SWITCH_CODE):
			self.tap_switch_code()
		self.enter_phone(phone)
		self.enter_password_or_code(code)
		self.tap_login()

	def tap_login(self):
		self.wait_click(self.BTN_LOGIN)

	def tap_switch_code_login(self):
		self.wait_click(self.BTN_SWITCH_CODE)

	# 兼容旧名（若外部代码使用 tap_switch_code）
	def tap_switch_code(self):
		self.tap_switch_code_login()

	def tap_forgot_password(self):
		self.wait_click(self.BTN_FORGOT)


