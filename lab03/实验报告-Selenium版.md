# 实验三报告：QQ邮箱采集（Selenium版）

- 班级：数据1241
- 姓名：杨素素
- 学号：112404260105
- 第1—2课时实验日期：2026年11月20日
- 第3—4课时实验日期：2026年11月20日
- 第5—6课时实验日期：2026年12月2日
- 第7—8课时实验日期：2026年12月2日
- 所用工具：Selenium
- 工具版本与运行环境：Selenium（Python 3 ipykernel，Docker 内 JupyterLab）；配套 Chromedriver 151.0.7922.138，可视化基础环境含 Playwright 1.62.0 与完整 Chromium
- 实验Notebook文件名：`qqmail_lab03.ipynb`
- GitHub原作业仓库链接：https://github.com/Su-su-y/bigdata-collection-labs-112404260105/tree/main/lab03
- 数据来源（教师练习邮件 / 自备无敏感练习邮件 / 其他，说明）：教师练习邮件（收件箱中的 DeepSeek 通知、QQ邮箱管理员及老师练习邮件）

> 四个阶段写在同一份报告中，最后统一提交一次。截图放在 `images/`，关键代码显示文件名、行号或单元位置，用红框标出，每项附2—3句话解释。只填写真实结果；未完成写明原因。截图、CSV和Notebook输出提交前脱敏，不展示登录凭据。

对应[学生指导书](实验指导书-Selenium版.md)。单元1—2为第一阶段，3—6为第二阶段，7—9为第三阶段，10—12为第四阶段；单元13为选做。

## 第一阶段：扫码登录（第1—2课时）

### 1. 环境和运行方式

- 使用的启动脚本：安装用 `install-visual.bat`，启动用 `start-course-visual.bat`（先核对离线镜像校验并安装，再运行启动脚本进入 JupyterLab）
- 运行位置：Docker内JupyterLab的Notebook代码单元
- 自己新建的Notebook文件名：qqmail_lab03.ipynb
- 所选工具版本：Selenium（Python 3 ipykernel 内核）
- 启动或依赖问题及处理：无；离线镜像经 SHA-256 校验后导入成功，启动后 JupyterLab 与可视化网页均正常打开

**截图：** 环境成功运行和工具版本，注意遮挡可视化连接中的认证信息。
![环境成功运行](images/01-start-success(1).png)
![环境成功运行](images/01-start-success(2).png)

### 2. 扫码与登录判断

- 人工完成的操作：在可视化浏览器画面中用手机QQ扫描登录二维码并确认登录
- 登录成功控件的定位方式和选择器：By.CSS_SELECTOR，".frame-sidebar-menu.sidebar-menu-active"（登录后的左侧收件箱菜单）
- 等待条件与最长等待时间：EC.presence_of_element_located，WebDriverWait(wd, 20)，最长等待 20 秒
- 本次实际结果：扫码后输出"登录成功"，并点击控件进入收件箱，成功登录

**截图：** 登录判断代码和真实成功输出；若失败，附实际报错。
![登录判断代码](images/01-login.png)
![真实成功输出](images/01-login-success.png)

说明：程序如何区分"页面已打开"和"已经登录"？

答：打开网页只用 `wd.get()` 加载页面，此时还在登录页，无法判断身份。程序等待的是登录成功后才会出现的控件——左侧菜单 `.frame-sidebar-menu.sidebar-menu-active`；只有该元素被检测到（说明已进入邮箱主界面），才打印"登录成功"，否则一直等待到超时。因此用"登录后特有控件是否出现"作为区分依据，而不是页面是否加载。

## 第二阶段：采集10封邮件并保存CSV（第3—4课时）

### 1. 页面分析与字段提取

| 目标 | 实际使用的定位方式 | 取值方法 |
|---|---|---|
| 一封普通邮件 | CSS_SELECTOR: `.mail-list-page-item.mail-list-page-wide-item`，按 `data-mailid` 逐封定位 | `row.get_attribute("data-mailid")` 取ID，`find_element` 取行内字段 |
| 发件人 | CSS_SELECTOR: `.cmp-account-nick` | `find_element(...).text` |
| 发件人邮箱 | CSS_SELECTOR: `.xmail-cmp-account-basic-info .cmp-email-address`（悬停发件人昵称后弹出的账户卡片中的邮箱地址） | `wait.until(EC.visibility_of_element_located(...))` 后取 `.text` |
| 主题 | CSS_SELECTOR: `.mail-subject` | `find_element(...).text` |
| 列表时间 | CSS_SELECTOR: `.mail-time` | `find_element(...).text` |

- 如何识别并跳过聚合入口：在行内用 `row.find_elements(By.CSS_SELECTOR, ".gg-unread-count")`，若返回非空列表（存在广告聚合标记）就 `return None` 跳过该行。
- 如何确保邮箱属于当前邮件，而不是上一封的卡片：先把鼠标移到本行时间节点 `.mail-time` 上，用 `wait.until(EC.invisibility_of_element_located(...))` 等上一张卡片消失；再悬停当前发件人昵称 `.cmp-account-nick`，用 `EC.visibility_of_element_located` 等 `.cmp-email-address` 卡片出现后才读取邮箱文本，保证取到的是当前这封邮件卡片里的地址。

**截图：** 一封邮件的父容器、关键字段定位代码，以及正确解析的一条脱敏样本。
![一封邮件的父容器](images/02-father.png)
![关键字段定位代码](images/02-locate(1).png)
![关键字段定位代码](images/02-locate(2).png)
![正确解析的一条脱敏样本](images/02-sample.png)




说明：选择一个字段，解释从页面节点到自己代码中选择器的过程。

答：以"主题"为例。在开发者工具中检查一封邮件行，发现主题文字位于 `<span class="mail-subject">` 节点内，且该节点在邮件行容器 `.mail-list-page-item.mail-list-page-wide-item` 中。于是把选择器写成 `.mail-subject`，并在 `read_list_mail` 中用 `row.find_element(By.CSS_SELECTOR, SUBJECT_CSS).text` 在每一行内部取值，保证取到的是当前这封邮件的主题。

### 2. CSV保存与回读

- 原始CSV本地路径：`private_data/mail_basic.csv`
- 公开CSV路径：`data/mail_basic_public.csv`
- 实际表头：发件人,邮箱,主题,时间
- 成功采集的普通邮件数：10
- CSV回读数据行数（不含表头）：10
- 是否为10条、每条4字段；若不符，说明原因：是，回读为 10 条、每条 4 字段（`df.head(10)` 显示 10 行）。邮箱列均为真实发件人地址（如 `support@sc.mail.deepseek.com`、`deepseek@al.mail.deepseek.com`、`lilaoshi445@139.com`），四字段取值正确。

**截图：** 框出 `pd.DataFrame()`、`to_csv()`、`read_csv()`，以及 `index=False`、编码和条数统计。
![CSV保存与回读](images/02-csv-save.png)

### 3. 样本核对

选第一封、中间一封和最后一封，逐字段对照页面与CSV。

| 样本 | 邮件位置或脱敏代号 | 发件人、邮箱、主题、时间是否一致 | 差异与处理 |
|---|---|---|---|
| 1 | 第1封（DeepSeek / Announcement on DeepSeek V4.1 Flash API Pricing / Sep 9） | 四字段均一致；邮箱 `support@sc.mail.deepseek.com` | 无差异。改用卡片字段 `.cmp-email-address` 后，CSV邮箱与网页悬停卡片地址一致 |
| 2 | 第5封（deepseek / DeepSeek 验证码 / Jun 22） | 四字段均一致；邮箱 `deepseek@al.mail.deepseek.com` | 无差异。邮箱列已取到悬停卡片中的真实地址，其余三字段正确 |
| 3 | 第10封（老师 / Re:【李老师139邮箱使用报告】/ Jul 06, 2025） | 四字段均一致；邮箱 `lilaoshi445@139.com` | 无差异。主题中的号码等敏感信息在公开CSV中需脱敏 |

**截图：** 脱敏后的3条核对证据。

![第一条样本核对](images/02-check(1).png)
![第五六条样本核对](images/02-check(2).png)
![第十条样本核对](images/02-check(3).png)

### 第二阶段检查记录

- [ ] 扫码登录和登录状态判断完成。
- [ ] 10封普通邮件采集、CSV保存和核对完成。
- [ ] 源码、原始数据、截图和本报告已在本地保存。

未完成项与下一次需要继续的工作：本阶段 10 条记录的四字段已全部采集并核对一致，原邮箱列取值错误问题已定位并修复——原因是 `EMAIL_CSS` 曾误用列表/账号栏节点（`.mail-sender`、`.profile-user-info .user-email`），取到聚合文本或顶部登录邮箱。修正为悬停卡片字段 `.xmail-cmp-account-basic-info .cmp-email-address`、悬停目标改为 `.cmp-account-nick` 后重新采集覆盖 `mail_basic.csv`，邮箱列已全部为真实发件人地址。后续如需公开CSV，须对第10封主题中的号码等敏感信息脱敏后再导出。

## 第三阶段：滚动采集与邮件ID去重（第5—6课时）

### 1. 滚动与等待

- 滚动容器选择器：`SCROLL_CSS = ".mail-list-page-items > .xmail-ui-float-scroll"`，限定在邮件列表区域，避免误选左侧菜单的滚动容器。
- 每批开始位置如何记录：批次循环开头用 `top = wd.execute_script("return arguments[0].scrollTop", get_box())` 读取当前 `scrollTop`。
- 下一屏位置如何计算：`height = clientHeight`、`full_height = scrollHeight`，`next_top = min(top + height, full_height - height)`；`if next_top <= top` 说明已到末尾。
- 怎样判断新一批已更新：滚动前用 `old_ids = get_ids()` 保存ID快照，滚动后 `wait.until(ids_changed)`，其中 `ids_changed` 比较 `_read_ids(driver) != old_ids`；20秒内ID列表不变则打印“滚动后列表未出现新ID，已到列表末尾”并停止。
- 实际停止原因（完成3批 / 末尾 / 异常，说明）：末尾。第1批采到15封后，`next_top <= top` 成立，打印“已到列表末尾”并 break。该账号收件箱只有15封真实邮件且一屏已全部加载，故只执行1批，第2、3批未运行。

**截图：** 滚动、等待列表ID变化、停止条件的代码与真实日志。
![代码与日志](images/03-code(1).png)
![代码与日志](images/03-code(2).png)


### 2. 邮件ID与去重

- 邮件ID来自哪个属性：列表行的 `data-mailid` 属性，由 `get_ids()`/`_read_ids()` 读取；`is_real_mail_id()` 会过滤空ID和 `CAD000_000...` 这类全0占位ID。
- `seen_ids` 在哪里创建，怎样跨批次共用：在 `collect_batches()` 中 `records, seen_ids = [], set()` 创建一次，作为参数传给 `parse_batch()`，同一轮的3批共用同一个集合。
- ID何时加入集合：只有 `read_list_mail()` 成功返回记录（`include_details=True` 时还要 `read_detail()` 也完成）后才 `seen_ids.add(mail_id)`；广告行、占位行、读取失败的行不入集。

**截图：** ID读取、重复跳过和集合更新代码。
![ID读取、重复跳过和集合更新代码](images/03-code(3).png)

| 批次 | 本批新增唯一邮件数 | 累计唯一邮件数 |
|---|---|---|
| 1 | 15 | 15 |
| 2 | 0（第1批后判定已到列表末尾，未执行） | 15 |
| 3 | 0（未执行） | 15 |

- 原始CSV：`private_data/mail_pages.csv`
- 公开CSV：`data/mail_pages_public.csv`
- CSV列数及表头（应为5列：邮件ID、发件人、邮箱、主题、时间）：5列，表头为 `邮件ID,发件人,邮箱,主题,时间`。
- CSV数据行数：15。
- 唯一ID数量：15（`page_df["邮件ID"].nunique()` = 15）。
- 重复ID数量：0（`duplicated().sum()` = 0）。
- 在同一运行中重复采集已有批次，新增条数：0（重放前5个已采集ID，`duplicate` 结果为 0）。
- 重复采集后，CSV是否增加记录：否，`CSV内容未变：True`，字节级完全一致。

**截图：** 回读数量、ID唯一性核对，以及同一次运行中重复采集新增0条的证据。
![统计结果与重复验证](images/03-result(1).png)
![统计结果与重复验证](images/03-result(2).png)


说明：为什么这项验证能证明去重，而仅仅关闭程序后重新覆盖CSV不能证明？

答：这项验证在**同一次运行**中复用同一个 `seen_ids`：把已经采过的5个真实邮件ID再次送进 `parse_batch()`，`if mail_id in seen_ids: continue` 直接跳过，因此新增0条，保存前后CSV字节完全不变。它验证的是运行时“集合内ID不再入集”的去重逻辑。而关闭程序后重新覆盖CSV，内存中的 `seen_ids` 已丢失，程序会把同一批邮件重新采集再写一遍文件，新旧结果没有可比性，也无法判断重复ID是否被拦截，所以不能证明去重。

## 第四阶段：邮件详情与正文采集（第7—8课时）

### 1. 进入详情并返回

- 试采CSV本地路径：`private_data/mail_details_trial.csv`（仅本地核对，不要求提交）
- 先行测试的3封邮件代号：① `ZC0010_gQHNRz~Mwowuu2oANB8i610`（DeepSeek V4.1 Flash API 定价公告，正文1292字符）；② `ZC0025_dvbNusKM7aMuu2oAQLXR510`（DeepSeek 验证码，89字符）；③ `ZC0007_szPNGWGMFFouu2oAheA8V10`（DeepSeek API 计费调整公告，779字符）。
- 点击详情的定位方式：`By.CSS_SELECTOR`，用行内主题 `.mail-subject`，`row.find_element(By.CSS_SELECTOR, SUBJECT_CSS).click()`；随后等 `.mail-detail-subject` 出现确认已进入详情。
- 正文容器选择器：`BODY_CSS = ".mail-detail-content"`。先用 `.mail-detail-subject` 确认详情页，再 `wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, BODY_CSS)))`；正文用元素 `.text` 读取（受保护的邮件文档里 `get_attribute("innerText")` 返回空）。
- 返回列表和恢复位置的方法：`BACK = (By.CSS_SELECTOR, ".mail-list-page-toolbar .left-wrap > .xmail-ui-btn")`。在 `finally` 中用 5 秒等待使返回按钮可点击后 `click()`，等 `ROW_CSS` 重新出现，再 `execute_script` 把 `scrollTop` 恢复为进入详情前记录的 `top`。
- 怎样重新定位滚动后的元素：恢复位置后用 `get_row(mail_id)` 按 `data-mailid` 重新查找目标行（进入详情前保存的元素已失效，不能复用）；`parse_batch()` 在每封处理前后都记录/恢复 `scrollTop`，避免悬停或跳转引起的自动滚动把后续ID挤出DOM。

**截图：** 进入详情、读取正文、返回和恢复列表位置的关键代码与运行输出。

![read_detail代码：BODY_CSS、BACK与scrollTop恢复](<images/屏幕截图 2026-12-02 164513.png>)

`read_detail()` 先记录当前 `scrollTop`，点击主题进入详情后依次等待 `.mail-detail-subject` 和 `.mail-detail-content`，用元素 `.text` 取可见正文；在 `finally` 中点击返回按钮、等列表行重新出现并恢复原滚动位置，保证后续邮件不漏采。

![试采3封的正文长度输出](<images/屏幕截图 2026-12-02 164528.png>)

先试采3封，正文长度分别为1292、89、779字符，与详情页可见文字一致；每封处理后都能正常返回列表继续采集。

![正式采集15条的统计输出](<images/屏幕截图 2026-12-02 164537.png>)

正式运行打印“第1批，新增15，累计15”“已到列表末尾”，`len(detail_df)=15`，重复ID数为0。

> 注：以上第2张为本地运行输出，其中测试邮件的QQ号与验证码已用马赛克打码（红框标出），公开提交版本不含真实号码。

### 2. 接入批次循环并核对

- 计划采集批次（通常3批；提前到末尾时说明）：计划3批；实际第1批采到15封后判定已到列表末尾提前停止，与阶段3相同。
- 正文CSV列数及表头（应为7列：邮件ID、发件人、邮箱、主题、时间、正文、附件文件）：7列，表头为 `邮件ID,发件人,邮箱,主题,时间,正文,附件文件`。
- 实际保存正文记录数：15。
- 有可见文字的正文数：14。
- 空正文或失败数及原因：1封。该邮件主题为 `(No subject)`、发件人是一个QQ号，详情页正文区域没有可见文字（纯图片或空邮件），如实保存为空字符串，未做OCR，未记为失败。
- 与阶段3邮件ID范围不同的原因（相同时写“一致”）：一致。15个ID完全相同且顺序一致，因为两阶段采集的是同一收件箱同一批邮件，正文阶段只是在5列基础上追加了“正文、附件文件”两列。
- 原始CSV：`private_data/mail_details.csv`
- 公开CSV：`data/mail_details_public.csv`

| 样本 | 邮件代号 | 正文实际字符数 | 与详情可见文字是否一致 | 返回后能否继续 |
|---|---|---|---|---|
| 1 | `ZC0010_gQHNRz~...`（DeepSeek定价公告） | 1292 | 一致 | 能 |
| 2 | `ZC0025_dvbNusKM7aMuu2oAQLXR510`（DeepSeek验证码） | 89 | 一致 | 能 |
| 3 | `ZC0007_szPNGWGMFFouu2oAheA8V10`（DeepSeek计费调整公告） | 779 | 一致 | 能 |

**截图：** 正文CSV的15行明细与表头核对（发件人、邮箱、正文三列含个人信息，已用马赛克打码并用红框标出；公开提交版本仅保留邮件ID、主题、时间等可公开字段）。

![正文CSV明细核对](<images/屏幕截图 2026-12-02 164656.png>)

截图显示 `mail_details.csv` 共15行记录，表头为 `邮件ID,发件人,邮箱,主题,时间,正文,附件文件`；正文列逐行对应详情页文字，其余五列与阶段3的 `mail_pages.csv` 一致，可凭邮件ID一一对应。

说明：怎样确认保存的是正文，而不是主题、摘要或整个页面？正文含换行时怎样统计邮件记录数？

答：正文取自详情页专属容器 `.mail-detail-content`，并先用 `.mail-detail-subject` 确认已进入详情页；列表页没有这个容器，所以不会读到主题或列表摘要。读取的是该容器元素的 `.text`（可见文字），第一封得到1292个字符的完整英文公告，明显不同于行内几十字的主题。统计邮件记录数用 `len(detail_df)` 或 `邮件ID` 的唯一数（15），不用文本行数：正文里的换行被pandas当成字段内的字符，CSV中一条记录仍占一行，按文本行数会把一封邮件算成多行。



## 问题与解决

- 遇到的问题、定位过程、修改及实测结果（没有可写“无”）：
  1. **邮箱列取错**：早期用 `.mail-sender` / `.profile-user-info .user-email`，取到聚合文本或顶部登录邮箱。改为先悬停 `.cmp-account-nick`，在页面级等 `.xmail-cmp-account-basic-info .cmp-email-address` 出现后取 `.text`，重采后10条邮箱全是真实发件人地址。
  2. **换账号后的全0占位行**：`CAD000_000...` 有 `data-mailid` 但没有真实发件人，悬停卡片永远不出现，等20秒后 `TimeoutException`。在 `get_ids()` 中用 `is_real_mail_id()` 过滤空ID和全0后缀ID，并用3秒短等的 `find_row()` 跳过已被虚拟列表移除的行；重跑后正常采到10条。
  3. **卡片残留与自动滚动**：悬停会触发列表滚动，上一封的卡片有时不消失，导致读到别人的邮箱。先把鼠标移到 `.mail-time` 等卡片 `invisibility`，再 `scrollIntoView` 并等 `.mail-list-page .ui-float-scroll-body-scrolling` 消失，重新 `get_row()` 后再悬停取邮箱。
  4. **返回详情后目标行找不到**：最初返回按钮用 `.xmail-ui-btn` 过于宽泛，点到了别的按钮，页面离开列表，`get_row()` 等20秒超时。改用 `.mail-list-page-toolbar .left-wrap > .xmail-ui-btn`，并在 `finally` 中等待列表、恢复 `scrollTop`、`get_row(mail_id)` 重新定位；15封正文全部采集成功。
  5. **正文读到列表文字 / 读不到正文**：`BODY_CSS` 曾用 `.mail-list-body`，它在列表页就存在，等待立即通过，正文列写成了 `Earlier / 广告邮件 / DeepSeek` 等列表文字；详情页正文又在受保护文档中，`get_attribute("innerText")` 为空。改用 `.mail-detail-content` + `.mail-detail-subject`，并用元素 `.text` 读取，试采3封长度变为1292、89、779，与详情页一致。
  6. **Jupyter运行旧代码**：多次修改磁盘上的 notebook 后，JupyterLab 仍执行浏览器缓存中的旧单元（新加的“步骤”标签始终没出现）。用 `文件 → 从磁盘重新加载笔记本` 解决，之后修改才真正生效。
  7. **可视化启动报 E_COURSE**：`start-course-visual.bat` 要求原工作区容器处于运行状态。先双击 `start-course.bat` 启动工作区，再启动可视化；关闭时先 `stop-course-visual.bat`，再 `stop-course.bat`，且不要重复点关闭入口。

- 尚未解决的问题或未完成步骤（没有可写“无”）：1封主题为 `(No subject)` 的邮件正文为空（详情页本身没有可见文字，可能是纯图片邮件），未做OCR，如实保留空字符串；第四阶段截图已插入并完成脱敏打码（QQ号、验证码、邮箱、正文均已打码）；第5—8课时日期按实际操作日记为2026年12月2日，如有出入请按实际修改；GitHub仓库链接已填（https://github.com/Su-su-y/bigdata-collection-labs-112404260105/tree/main/lab03）。


## 思考题

1. 人工扫码完成了什么？程序如何判断已经登录？为什么不能只用固定等待？

   答：人工在手机QQ上确认授权，让浏览器获得登录态（Cookie），这一步不能由程序代劳。程序用 `WebDriverWait(wd, 600).until(EC.element_to_be_clickable(inbox))` 等待只有登录后才会出现的左侧收件箱菜单 `.frame-sidebar-menu.sidebar-menu-active` 可点击，出现即判定登录成功并点击进入。固定等待不可靠：扫码快慢因人而异，等短了页面还没登录就去点元素会失败，等长了白白浪费时间；显式等待以控件的真实状态为准，600秒只是上限。

2. 为什么按邮件ID去重，而不按发件人或主题？结合自己的实测说明。

   答：发件人和主题都可能重复。我的15封里，主题“DeepSeek 验证码”出现4次、“QQ邮箱祝你生日快乐”出现4次，发件人“deepseek”也有多封；若按这两项去重，会把不同邮件误判为同一封而漏采。邮件ID来自 `data-mailid`，是列表给每封信的唯一标识，滚动前后保持稳定。实测15个ID全部唯一（`nunique()`=15，`duplicated().sum()`=0），重放前5个ID时新增0条、CSV字节未变，说明按ID去重既准确又可验证。

3. 列表摘要和详情正文有什么区别？返回列表后如何避免失效元素和漏采？

   答：列表摘要是行内 `.mail-subject` 的简短主题，配合发件人、时间便于快速浏览；详情正文是点开邮件后 `.mail-detail-content` 里的完整内容，例如第一封有1292个字符，含换行和完整句子。返回列表后，进入详情前保存的元素已经失效，不能复用：先等列表容器出现、把 `scrollTop` 恢复成进入详情前记录的值，再用 `get_row(mail_id)` 按 `data-mailid` 重新查找目标行。`parse_batch()` 每封处理前后都记录/恢复 `scrollTop`，避免悬停和详情跳转引起的自动滚动把后续ID挤出DOM，从而不漏采。

4. 结合所选工具，说明一次真实问题的定位与修改。若使用AI，写明哪些建议经过自己的运行核对。

   答：以Selenium下“正文读到列表文字”为例。起初 `BODY_CSS=".mail-list-body"`，`wait.until` 立即通过，因为该容器在列表页就存在，正文列写成了 `Earlier / 广告邮件 / DeepSeek` 等列表内容。打开一封邮件用开发者工具检查，发现详情页专属容器是 `.mail-detail-content`，于是改用它并增加 `.mail-detail-subject` 作为进入详情的等待条件；同时发现 `get_attribute("innerText")` 在受保护文档中返回空，改用元素 `.text`。修改后试采3封正文长度为1292、89、779，与详情页可见文字一致，正式采集15条。AI主要用于帮助阅读Selenium报错栈和提示“选择器可能在列表页就存在”这类排查方向；我按它的建议用开发者工具核对了容器，并把“等滚动标记消失后再重取行”“用 `.text` 而不是 innerText”等建议在自己的notebook里运行验证后才写入。AI最初给的返回按钮 `.xmail-ui-btn` 在实际运行中点错了按钮，我没有直接采用，而是改用F12确认的精确选择器，并验证了15封都能正常返回。


## 最终统一提交检查

- [x] 四阶段在同一份报告中，已区分必做和选做；未完成项如实说明。
- [x] 原仓库 `lab03/` 中包含自己补全的 `qqmail_lab03.ipynb`、三份公开CSV、报告和脱敏截图。（三份公开CSV已生成在 `data/`；四阶段截图已插入并完成打码，`private_data/` 原始邮件CSV不上传）
- [x] 原始邮件和私人附件保留在本地，未上传Cookie、登录态文件、账号密码、`.env`或认证连接地址。
- [x] Notebook输出已检查，GitHub上的图片和数据能正常打开。（已核对 `lab03/` 下26个文件均在仓库中）
- [x] 四阶段结束后统一上传实验三，学习通提交原作业仓库链接。仓库地址：https://github.com/Su-su-y/bigdata-collection-labs-112404260105

数据和截图的脱敏方法；各CSV之间怎样保持ID及字段对应关系：

脱敏方法：`data/` 下三份公开CSV把邮箱用户名替换为 `***`（保留域名便于核对来源），主题和正文中的手机号、QQ号、验证码等6位以上数字串替换为 `***`，主题中的“李老师”改为“老师”，正文里的QQ邮箱同样打码；邮件ID是系统随机串、不含登录凭据，予以保留用于三份CSV关联。截图只截代码、运行输出和详情页局部，避开账号、Cookie和可视化连接认证信息；试采输出中的QQ号/验证码、明细CSV中的发件人/邮箱/正文列均已用马赛克打码并加红框标记，原始截图仅保存在本地 `D:\lab03_private_backup/`，不随仓库上传。对应关系：三份CSV都保留同一 `邮件ID` 列；阶段2的 `mail_basic.csv` 没有ID，但它是阶段3的前10条，主题、时间、邮箱（脱敏后）完全一致；`mail_pages.csv` 与 `mail_details.csv` 的15个ID完全相同且顺序一致，后者只是在前者5列基础上追加“正文、附件文件”两列，因此可用邮件ID一一对应。

如使用AI，简述它帮助了什么，以及自己编写、修改、运行和核对了什么：

AI主要用于帮助阅读Selenium报错栈、定位选择器写错和Jupyter缓存导致旧代码不生效等问题，并给出排查思路。四阶段代码由我在其建议基础上逐单元补全、运行和调试；每次修改后都重新执行相关单元，核对CSV条数、正文长度和ID唯一性，未核对通过的建议（如宽泛的返回按钮选择器）没有采用。脱敏CSV由本地脚本生成，并核对了行数、列数和打码结果。
