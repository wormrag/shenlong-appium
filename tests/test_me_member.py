"""验证“我的”与“会员”页的关键入口/信息存在。"""
from pages.home_page import HomePage
from pages.me_page import MePage
from pages.member_page import MemberPage


def test_me_entries_exist(driver):
	# 进入“我的”页
	home = HomePage(driver)
	home.goto_me()
	me = MePage(driver)
	assert me.is_loaded()
	# 列表较长，先滚动再判断
	assert me.ensure_visible_by_text("购买记录") or me.ensure_visible_by_text("在线客服") or me.ensure_visible_by_text("意见反馈")


def test_member_basic_info(driver):
	# 进入“购买/会员”页
	home = HomePage(driver)
	home.goto_vip()
	member = MemberPage(driver)
	# 兜底：至少“立即购买”或出现“购买”Tab（语义可达）
	assert member.has_any_plan() or member.exists(member.BTN_BUY_NOW) or member.exists(member.TAB_VIP_DESC)

