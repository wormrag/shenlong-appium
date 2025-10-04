### Appium 实战落地记：在“神龙加速”App 的自动化框架与实践分享

这是一份面向团队的经验沉淀，记录了我在“神龙加速”这类 Flutter 技术栈 App 上从零搭建 Appium 自动化、并让它稳定跑起来的全过程。文中既有方法论，也有足够“能拎走就用”的工程细节。

---

#### 为什么选 Appium（而不是别的）
Appium 基于 WebDriver 协议，语言与平台无关：Android 用 UiAutomator2、iOS 用 XCUITest，同一套思路跨端复用。生态成熟（Inspector、第三方驱动、报告与并行插件充足），且天然契合 Page Object，把“测试意图”与“页面交互”解耦，利于团队长期维护与扩展。

#### 一句话原理
测试脚本 → Appium Server → 平台驱动（UiAutomator2/XCUITest）→ 设备执行 → 回传结果。定位问题时按这条链路从外到内排查：客户端代码、Server 日志、驱动/设备日志。

---

### 框架设计与工程落地
- 技术栈：Appium v3 + Selenium 4 + Appium-Python-Client 3.x + pytest
- 目录分层：`pages/`（Page Objects）· `tests/`（用例）· `utils/`（工具）· `data/`（测试数据）· `conftest.py`（驱动/数据/登录前后置）
- Capabilities：使用 v3 Options API（`UiAutomator2Options().load_capabilities(...)`），舍弃“过时的 desired_capabilities”，彻底解决兼容性坑
- 运行护栏：Appium 未启动/会话创建失败时统一 skip，避免“环境不齐全”造成误报
- 数据驱动：`data/users.yaml` + 环境变量覆盖，做到多人多机一致可跑

> 经验：先把“冒烟集合”打通，再逐步加覆盖。不要一开始追求大而全。

---

### Page Object 划分与职责（重点）
1) BasePage（基座）
- 显式等待：`wait_visible / wait_click / exists`，`APPIUM_TIMEOUT` 可调，`poll_frequency=0.3s`
- Flutter 兜底：`click_by_text_or_desc`（textContains/descriptionContains）→ 短 XPath → `click_clickable_button` → `scroll_to_text` → 相对坐标 `tap_relative`
- 通用弹窗：`handle_common_dialogs()` 覆盖“允许/确定/同意/取消/确认/是/否”等
- 诊断：`save_debug()` 自动落地 page_source + 截图到 `reports/dumps`

2) HomePage（导航与加速）
- 底部 Tab 稳定切换（加速/购买/我的）
- 加速动作：`connect()/disconnect_if_connected()` + `wait_until_connected/disconnected`

3) LoginPage（登录）
- `open_login()` 若已在登录页则直接返回
- Flutter 输入框策略：先 text/desc/XPath/实例索引多候选，`send_keys` 失败再 `set_value` 直写，必要时点击坐标激活后重试
- 支持“验证码登录/密码登录”模式切换

4) MePage（我的）
- `open_profile()` 聚合“头像区域/右上角箭头/文本候选/滚动/坐标网格”的多策略进入个人信息页
- 常用入口：购买记录、设备管理、关于我们……均封装为清晰方法

5) MeProfilePage（个人信息/账户设置）
- `tap_logout()`：滚动 + 多文案候选 + XPath 兜底 + 弹窗处理 + 回未登录态等待

6) MemberPage / PayPage（会员与支付）
- 校验支付方式可见性，拉起三方支付后用 `wait_for_package()` 判断前台包（WeChat/Alipay）

> 命名约定：Page 方法以业务动作命名（如 `open_profile()`、`connect()`），测试层表达“意图”，交互细节全部下沉到 Page 层。

---

### 在 Flutter 场景下的定位与稳定性
痛点：大量节点无稳定 resource-id/desc，纯文本也可能变化。

解法：
- “宽进严出”的多候选：`textContains/descriptionContains` → 短 XPath → 可点击按钮/坐标兜底
- 结果用“页面标题/包名切换”等硬信号校验，而不是“点击就当成功”
- 输入框问题（焦点/键盘拦截）：相对坐标点击后 `send_keys`，不行就 `set_value` 直写

---

### 登录与“个人信息入口”的特殊处理
现实中，“个人信息”入口并非稳定控件：可能是头像、右上角箭头、或带“资料/脱敏”的区域。我们把它抽象成 `open_profile()`：
- 先尝试文本/desc → 可点击控件 → 顶部坐标 → 滚动 + 再尝试 → XPath 兜底 → 右上角网格坐标循环
- 若仍不稳，则直接“pm clear 强制回未登录态”，从登录入口继续流程，不让用例被入口不稳牵制

> 设计原则：能稳就稳，若有不确定性必须给出自动绕行，不让 CI 卡死。

---

### 用例组织与数据
- pytest 标记：`@smoke / @pay / @webview / @login` 分层运行
- 数据外置：`data/users.yaml` + 环境变量覆盖，同一套用例可随人/随机切换
- 状态等待：连接/断开、登录/登出、包名切换，一律有明确等待方法，不在测试里写 `sleep`

---

### 性能与稳定性落点
- 少 `sleep` 多等待；`--maxfail=1` 快速暴露问题
- 会话复用：pytest session 级 driver，减少重复冷启动
- 并行策略：多设备用 `-n auto`；单设备不要盲并
- 设备与权限：`autoGrantPermissions` + 关闭动画，初次安装更顺滑
- 诊断工具链：
  - 一键 `adb logcat --pid`（屏蔽 FrameEvents/Choreographer 噪声，实时+落盘）
  - 失败自动保存 page_source 与截图
  - `pytest-html` 自包含报告

---

### CI 接入建议
1) 校验 Appium Server → 运行冒烟 → 产出报告与快照 → 归档制品
2) 逐步扩到多机型矩阵与并行（`-n auto`）
3) 第三方支付链路先做“可达性验证”（拉起到前台包），真正扣费/回调走接口或联调替代
4) 推动端侧“可测性约束”：补充稳定 `content-desc`（Flutter Semantics.label），大幅减少 XPath/坐标点击

---

### 我自己的几条“硬规则”
1) Page 层抽象到位，测试层只写“意图”
2) 失败必须可诊断：日志、截图、page_source 缺一不可
3) 对“不稳定”给自动绕行策略（如 `pm clear` 回未登录态）
4) 每一个“状态迁移”都要有等待方法

---

### 收获与展望
这次实践让框架从“能跑”进化到“可维护”：Page 抽象、等待与兜底、数据与日志体系都可复用到别的 App。接下来两件事最关键：其一，与客户端约定 `content-desc` 规范，提高可测性；其二，把并行与机型矩阵纳入日构建，让回归变成流水线的稳定绿条。

> 结论：先把“稳”做到 80 分，再谈“多与快”。稳定的积木在，自动化规模与价值自然会长出来。


