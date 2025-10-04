## Appium 自动化测试框架（神龙加速 App）

本项目是在 Windows + Android 真机环境下，基于 Appium v3 与 pytest 搭建的移动端 UI 自动化框架，已适配 Flutter 场景的定位与稳定性优化，可直接用于“神龙加速”App 的冒烟与核心流程验证，并可扩展到其他 App。

### 技术栈与版本
- Appium Server v3.x（Node.js ≥ 18）
- Appium-Python-Client 3.x（Selenium 4）
- pytest 8.x、pytest-xdist、pytest-html
- adb / Android SDK Platform-Tools

### 目录结构
- `pages/`：Page Object 层（`base_page.py`、`home_page.py`、`login_page.py`、`me_page.py`、`me_profile_page.py`、`member_page.py`、`pay_page.py` 等）
- `tests/`：用例（`test_smoke.py`、`test_auth.py`、`test_connect.py`、`test_member_pay.py` 等）
- `utils/`：工具（`data_loader.py`）
- `data/`：测试数据（`users.yaml`）
- `reports/`：测试报告与运行时快照（`report.html`、`dumps/`）
- `conftest.py`：pytest fixtures 与驱动生命周期、capabilities、数据加载
- `pytest.ini`：pytest 标记与默认参数
- `requirements.txt`：依赖锁定

### 环境准备
1) 安装 Node.js 与 Appium Server
```powershell
npm i -g appium
appium -v
```
2) 安装 Android SDK Platform-Tools，确保 `adb` 可用：
```powershell
adb devices
```
3) 安装 Python 依赖
```powershell
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 启动 Appium Server（建议落盘日志）
```powershell
appium --log reports\appium_server.log
```

### 运行前必读（环境变量）
可按需在 PowerShell 中导出，或写入系统环境变量：
- `APPIUM_SERVER_URL`：默认 `http://127.0.0.1:4723`
- `ANDROID_APP_PACKAGE`：默认 `com.xiaobei.shenlongip`
- `ANDROID_APP_ACTIVITY`：默认 `.MainActivity`
- `ANDROID_APP_WAIT_ACTIVITY`：默认 `*`
- `ANDROID_UDID`：指定目标设备（多设备时必需）
- `ANDROID_APP_PATH`：apk 路径（提供该项时将优先安装 apk）
- `TEST_PHONE` / `TEST_CODE` / `TEST_PASSWORD`：登录用账号数据（也可放到 `data/users.yaml`）
- `APPIUM_TIMEOUT`：显式等待超时（秒），默认 `12`

### 数据驱动示例（`data/users.yaml`）
```yaml
sandbox_accounts:
  - phone: "13800000000"
    code: "123456"
    password: "yourPassword"
```
使用说明：
1) 初次使用请将 `data/users.yaml.example` 复制为 `data/users.yaml` 并填写真实值；
2) `data/users.yaml` 已加入 `.gitignore`，不会被提交到仓库；
3) 也可通过环境变量 `TEST_PHONE/TEST_CODE/TEST_PASSWORD` 覆盖。

### 快速运行
1) 冒烟集合
```powershell
pytest -v -m smoke --html=reports/report.html --self-contained-html
```
2) 登录密码流程（带实时日志并落盘）
```powershell
$env:APPIUM_TIMEOUT="8"; pytest -vv -s --log-cli-level=INFO \
  --log-cli-format="%(asctime)s %(levelname)s [%(name)s] %(message)s" \
  --log-file=reports\run.log --log-file-level=INFO \
  --log-file-format="%(asctime)s %(levelname)s [%(name)s] %(message)s" \
  --html=reports\report.html --self-contained-html \
  tests\test_auth.py::test_password_login_flow
```
3) 并行（多设备场景）
```powershell
pytest -v -m smoke -n auto
```

### 报告与快照
- HTML 报告：`reports/report.html`
- 失败/卡住快照：`reports/dumps/`（自动保存 page_source 与截图）

### 仅抓当前 App 的设备日志（logcat）
一键自动识别“当前前台包名→PID→过滤噪声→落盘”：
```powershell
$pkg=([regex]::Match((adb shell dumpsys window | findstr mCurrentFocus),' ([^ /\r\n]+)/')).Groups[1].Value; if(-not $pkg){$pkg=([regex]::Match((adb shell dumpsys activity activities | findstr mResumedActivity),' ([^ /\r\n]+)/')).Groups[1].Value}; Write-Host "pkg=$pkg"; $appPid=(adb shell pidof $pkg).Trim(); if(-not $appPid){$appPid=((adb shell ps | findstr $pkg) -replace '\s+',' ' | % { ($_ -split ' ')[1] }) -join ' '}; Write-Host "pid=$appPid"; New-Item -ItemType Directory -Force logs | Out-Null; adb logcat -c; $log="logs\logcat_info_$($pkg)_$(Get-Date -f yyyyMMdd_HHmmss).txt"; $pidArgs=($appPid -split '\s+') | % { '--pid', $_ }; & adb logcat -v time @pidArgs "*:I" | Select-String -NotMatch 'FrameEvents|Choreographer|OpenGLRenderer|EGL_emulation|Parcel' | Tee-Object -FilePath $log
```

### Page Object 设计要点（已适配 Flutter 场景）
- `BasePage`
  - 显式等待：`wait_visible / wait_click / exists`
  - 文本/无障碍定位：`click_by_text_or_desc(["xxx"])`
  - 多候选兜底：`click_first_available([...])`
  - 滚动：`scroll_to_text("xxx")`（UiScrollable）
  - 坐标点击：`tap_at(x,y)`、`tap_relative(xr, yr)`
  - 弹窗处理：`handle_common_dialogs()`（允许/确定/同意/取消/确认/是/否）
- `LoginPage`
  - 适配两输入框均为 `android.widget.EditText` 的 Flutter 页面；
  - 支持 `send_keys` 失败后的 `set_value` 直写兜底；
  - 提供 `open_login()/login_with_password()/login_with_code()`。
- `MePage`
  - `open_profile()` 同时支持头像区域、右上角箭头、文本候选、滚动与坐标网格兜底进入个人信息页；
  - 必要时走“强制回未登录态”绕行（见下）。

### 登录前置与强制回未登录态
`tests/test_auth.py` 在检测到“已登录但入口不稳定”时，会通过 `mobile: shell pm clear <package>` 清理应用数据，保证回到未登录态再执行密码登录流程，从而绕过不稳定入口。

### 常见问题与处理
- `TypeError: WebDriver.__init__() got an unexpected keyword argument 'desired_capabilities'`
  - 使用 Options API：`UiAutomator2Options().load_capabilities(caps)`。
- 找不到 Appium / Node
  - 确认 Node/npm 已安装并加入 PATH；或用 `npx appium` 启动。
- Flutter 页面定位不稳
  - 先 `textContains/descriptionContains`，必要时补短 XPath；再兜底“可点击 Button/坐标点击”；最后以页面标题或关键元素做校验。
- 退出登录按钮找不到
  - `MeProfilePage.tap_logout()` 内置多候选与滚动、XPath 兜底；若仍失败，建议反馈实际文案或补充无障碍标签（Semantics.label）。
- Windows PowerShell `$PID` 报只读
  - `$PID` 是保留变量，请改用 `$appPid`。

### pytest 标记与选择执行
- `@pytest.mark.smoke`：冒烟集合
- `@pytest.mark.pay`：支付拉起验证
- `@pytest.mark.webview`：WebView/混合页

选择命令示例：
```powershell
pytest -v -m smoke
pytest -v -k "login and not pay"
```

### CI 建议
1) 校验 Appium Server 连通 → 运行冒烟集合 → 产出报告/快照 → 归档制品。
2) 逐步扩展到多设备矩阵与并行（`-n auto`），对不稳定链路（第三方支付）优先做“可达性验证”。
3) 与客户端约定可测性：补充稳定的无障碍 `content-desc`，减少 XPath 与坐标点击的使用。

### 贡献与扩展
- 新页面：在 `pages/` 新增文件，继承 `BasePage`，暴露业务意义清晰的方法（动作/断言）。
- 新用例：在 `tests/` 新增 `test_xxx.py`，仅表达“测试意图”，具体交互放到 Page 层。
- 新数据：补充 `data/*.yaml`，通过 `utils/data_loader.py` 加载。

### 版权与说明
本仓库仅用于测试开发与学习研究。请在合规与授权的前提下使用第三方应用与账号数据。

运行指南
1. 安装依赖
   pip install -r requirements.txt

2. 启动 Appium Server（默认端口 4723）
   appium -p 4723

3. 连接 Android 设备并授权
   adb devices  # 确认状态为 device

4. 运行用例
   pytest -v --maxfail=1 --disable-warnings

环境变量（可选）
- APPIUM_SERVER_URL: 默认 http://127.0.0.1:4723
- ANDROID_APP_PATH: 安装包路径（设置后将忽略包名/Activity）
- ANDROID_APP_PACKAGE: 默认 com.xiaobei.shenlongjp
- ANDROID_APP_ACTIVITY: 默认 .MainActivity
- ANDROID_UDID: 指定真机序列号

元素抓取与审阅
- 运行：pytest -v tests/test_dump_pages.py
- 产物：dumps/ 目录下生成 home/vip/me 的 XML 与 CSV，便于查找可用的 id/content-desc/text



