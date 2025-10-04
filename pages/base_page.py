"""
页面基类：封装通用等待与基础交互，供所有具体页面继承。
"""
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from appium.webdriver.common.appiumby import AppiumBy
import time
import os


DEFAULT_TIMEOUT = int(os.environ.get("APPIUM_TIMEOUT", "12"))


class BasePage:
	"""所有页面对象的基类。

	参数
	- driver: Appium/Selenium 的 WebDriver 实例
	"""
	def __init__(self, driver):
		self.driver = driver
		self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT, poll_frequency=0.3)

	def wait_visible(self, locator):
		"""等待元素可见并返回元素。"""
		return self.wait.until(EC.visibility_of_element_located(locator))

	def wait_click(self, locator):
		"""等待元素可见后点击，返回该元素。"""
		el = self.wait_visible(locator)
		el.click()
		return el

	def exists(self, locator) -> bool:
		"""在超时时间内等待元素出现；出现返回 True，否则 False。"""
		try:
			self.wait.until(EC.presence_of_element_located(locator))
			return True
		except Exception:
			return False

	def click_first_available(self, locators, per_locator_timeout: int = 4) -> bool:
		"""按顺序尝试点击第一个出现的 locator，适合多种候选定位的兜底。"""
		for loc in locators:
			try:
				el = WebDriverWait(self.driver, per_locator_timeout).until(
					EC.visibility_of_element_located(loc)
				)
				el.click()
				return True
			except TimeoutException:
				continue
		return False

	# ---------- 兼容 Flutter/无 id 的通用查找辅助 ----------

	def click_by_text_or_desc(self, substrings: list[str], per_locator_timeout: int = 4) -> bool:
		"""按给定文本子串，依次尝试 textContains/descriptionContains 点击。"""
		candidates = []
		for s in substrings:
			candidates.append((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{s}")'))
			candidates.append((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().descriptionContains("{s}")'))
		# XPath 兜底
		for s in substrings:
			candidates.append((AppiumBy.XPATH, f'//*[contains(@text, "{s}")]'))
		return self.click_first_available(candidates, per_locator_timeout)

	def click_clickable_button(self, per_locator_timeout: int = 4) -> bool:
		"""点击第一个可见可点的 Button（在无文本/无desc时兜底）。"""
		return self.click_first_available([
			(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().className("android.widget.Button").clickable(true)')
		], per_locator_timeout)

	def scroll_to_text(self, text: str, container_scrollable: bool = True):
		"""通过 UiScrollable 滚动直到包含指定文本/描述的元素出现在视图中。"""
		# 1) textContains
		selector_text = (
			AppiumBy.ANDROID_UIAUTOMATOR,
			f'new UiScrollable(new UiSelector().scrollable({str(container_scrollable).lower()})).'
			f'scrollIntoView(new UiSelector().textContains("{text}"))'
		)
		try:
			self.driver.find_element(*selector_text)
			return True
		except Exception:
			pass
		# 2) descriptionContains（适配 Flutter 语义标签）
		selector_desc = (
			AppiumBy.ANDROID_UIAUTOMATOR,
			f'new UiScrollable(new UiSelector().scrollable({str(container_scrollable).lower()})).'
			f'scrollIntoView(new UiSelector().descriptionContains("{text}"))'
		)
		try:
			self.driver.find_element(*selector_desc)
			return True
		except Exception:
			return False

	def wait_for_package(self, package: str, timeout: int = 20) -> bool:
		"""等待当前前台包名变为指定值。"""
		end = time.time() + timeout
		while time.time() < end:
			if (self.driver.current_package or "").startswith(package):
				return True
			time.sleep(0.3)
		return False

	# ---------- 通用弹窗/权限处理 ----------

	COMMON_ACCEPT_TEXTS = [
		"允许",
		"始终允许",
		"仅在使用期间允许",
		"确定",
		"我知道了",
		"同意",
		"确认",
		"是",
	]

	COMMON_DISMISS_TEXTS = [
		"取消",
		"暂不",
		"下次再说",
		"关闭",
		"否",
		"不了",
	]

	def click_any_by_texts(self, texts: list[str], per_locator_timeout: int = 2) -> bool:
		cands = []
		for t in texts:
			cands.append((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().text("{t}")'))
			cands.append((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{t}")'))
			cands.append((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().descriptionContains("{t}")'))
		return self.click_first_available(cands, per_locator_timeout)

	def handle_common_dialogs(self) -> bool:
		"""处理常见权限/确认弹窗，返回是否处理过。"""
		return self.click_any_by_texts(self.COMMON_ACCEPT_TEXTS) or self.click_any_by_texts(self.COMMON_DISMISS_TEXTS)

	def swipe_up(self, times: int = 1, ratio: float = 0.7, duration: int = 300):
		"""上滑页面若干次，帮助暴露底部元素。"""
		size = self.driver.get_window_size()
		x = int(size.get('width', 1080) * 0.5)
		start_y = int(size.get('height', 1920) * 0.8)
		end_y = int(start_y - size.get('height', 1920) * ratio)
		for _ in range(max(1, times)):
			try:
				self.driver.swipe(x, start_y, x, end_y, duration)
				time.sleep(0.3)
			except Exception:
				break

	def tap_at(self, x: int, y: int, duration: int = 80):
		"""坐标点击（用 0 距离 swipe 模拟），适配顶部头像区域等无文本入口。"""
		try:
			self.driver.swipe(x, y, x, y, duration)
			time.sleep(0.2)
		except Exception:
			pass

	def tap_relative(self, x_ratio: float, y_ratio: float, duration: int = 80):
		"""按相对比例点击屏幕（0-1），便于点击右上角箭头等区域。"""
		size = self.driver.get_window_size()
		x = int(size.get('width', 1080) * max(0.0, min(1.0, x_ratio)))
		y = int(size.get('height', 1920) * max(0.0, min(1.0, y_ratio)))
		self.tap_at(x, y, duration)

	def save_debug(self, prefix: str = "debug") -> tuple[str, str]:
		"""保存当前 page_source 与截图到 reports/dumps，返回(页面XML, 截图PNG)路径。"""
		import os, datetime
		folder = os.path.join("reports", "dumps")
		os.makedirs(folder, exist_ok=True)
		ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
		xml_path = os.path.join(folder, f"{prefix}_{ts}.xml")
		png_path = os.path.join(folder, f"{prefix}_{ts}.png")
		try:
			with open(xml_path, "w", encoding="utf-8") as f:
				f.write(self.driver.page_source)
		except Exception:
			xml_path = ""
		try:
			self.driver.get_screenshot_as_file(png_path)
		except Exception:
			png_path = ""
		return xml_path, png_path


