"""启动连通性用例：仅验证会话与当前包名，避免依赖具体UI文案。"""


def test_app_launch(driver):
	# 会话已创建且当前包名为被测App
	assert driver.session_id
	assert driver.current_package.startswith("com.xiaobei.shenlong")


