# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据1241
- 姓名：杨素素
- 学号：112404260105
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3、Scrapy 2.19.0、MySQL 8.4.11
- GitHub原作业仓库链接：https://github.com/Su-su-y/bigdata-collection-labs-112404260105
对应[实验指导书](实验指导书-Scrapy版.md)。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：Docker Desktop 启动后，在课程环境目录运行 `start-course.bat` 打开 JupyterLab，通过 JupyterLab Terminal 操作；本次实际在课程工作区容器 `smartpark-student-course-workspace-1` 内执行等价命令。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`
- `scrapy.cfg` 的位置：`/home/pwuser/workspace/lab04/shici/scrapy.cfg`
- 工程名与爬虫名：工程 `shici`，爬虫 `tangshi`
- `scrapy list` 的结果：`tangshi`

**截图：** 版本、工程目录和爬虫名称。`images/stage1_env.png`

![images/stage1_env.png](images/stage1_env.png)

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 容器内的 `span` | `//div[@class='typecont']/span`（再 `[:10]`） | `typecont` 是分类容器，每个 `span` 正好是一首诗；切片只取前10首 |
| 名称 | `span` 内 `a` 标签的文字 | `a/text()` | 诗名是 `a` 的直接文本，`text()` 读取文字节点 |
| 作者 | `span` 的直接文本，在 `a` 标签之后、括号内 | `text()`（再 `.replace("(", "").replace(")", "")`） | 作者不在 `a` 里面，是 `span` 自己的文本，取到 `(元稹)` 后去掉括号 |
| 详情链接 | `a` 的 `href` 属性 | `a/@href` | `@href` 读属性，得到相对链接 `/gushiwen/ts/shiwenv_...`，需再拼站点域名 |

- 列表页实际地址、状态或跳转：`http://www.bspider.top/gushiwen/ts`，服务器自动补 `/` 跳转到 `/gushiwen/ts/`，最终状态 200；期间站点曾短暂返回 502/530，恢复后重新请求成功。
- 本轮找到的节点数：10（终端打印“列表节点数： 10”）。
- 为什么作者不能用 `a/text()` 提取：真实节点是 `<span><a href="...">行宫</a>(元稹)</span>`，`a` 标签内部只有诗名，作者是 `span` 的直接文本。用 `a/text()` 只能得到诗名，取不到作者。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：`row` 是当前这一首诗的节点，在它内部取值才能保证10次循环得到10首不同的诗；若每次都从 `response` 重新取第一条，10条记录都会变成“行宫 元稹”。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。`images/stage1_xpath.png`

![images/stage1_xpath.png](images/stage1_xpath.png)
![images/stage1_xpath.png](images/stage1_xpath（1）.png)
![images/stage1_xpath.png](images/stage1_xpath（2）.png)
![images/stage1_xpath.png](images/stage1_xpath（3）.png)

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`。
- 本阶段实际赋值的字段：`name`、`author`（`content` 留给第三阶段，`url` 按教材声明但本阶段不填、不导出）。
- `yield item` 所在位置：`parse()` 的 `for row in rows` 循环内，每首诗新建 `ShiciItem()`、填好两个字段之后。
- 解释 `print()` 和 `yield` 的区别：`print()` 只是把内容显示在终端，数据不会进入Scrapy管道；`yield item` 把这一条结构化数据交给Scrapy引擎，导出器和管道才能收到它。写在循环里每次输出一首，不会像 `return` 那样在第一首就结束函数。

**截图：** Item定义和输出代码。`images/stage2_item_csv.png`

![images/stage2_item_csv.png](images/stage2_item_csv(1).png)
![images/stage2_item_csv.png](images/stage2_item_csv(2).png)
![images/stage2_item_csv.png](images/stage2_item_csv(3).png)
![images/stage2_item_csv.png](images/stage2_item_csv(4).png)


### 2. CSV保存与回读

- 实际运行命令：`scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log`
- CSV路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_list.csv`
- 编码与表头顺序：本次导出用 `utf-8-sig`（仅命令行覆盖），pandas 也用 `utf-8-sig` 回读；表头顺序为 `name,author`。
- CSV回读记录数（不含表头）：10。
- 缺失数量与不同名称数量：`name` 缺失0、`author` 缺失0；不同名称数量10。
- `phase2.log` 的 `item_scraped_count`：10。

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 一致 | 无差异 |
| 中间一条 | 杂诗 | 王维 | 一致 | 无差异（第5条） |
| 最后一条 | 哥舒歌 | 西鄙人 | 一致 | 无差异 |

**截图：** 实际表头、pandas回读结果及统计。`images/stage2_item_csv.png`

![images/stage2_item_csv.png](images/stage2_item_csv.png)

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`
- Request中meta的键名和保存的对象：键名 `kk`，保存当前这首诗词的 `ShiciItem` 对象（此时已含 `name`、`author`）。
- callback指定的方法：`self.parse_detail`
- 接收Item的位置：`parse_detail()` 第一行 `item = response.meta["kk"]`。
- 为什么callback后面不加括号：这里要传的是函数对象，让Scrapy在详情响应回来时再调用；写 `self.parse_detail()` 会立刻执行函数并把返回值当回调。
- 为什么不能用一个全局变量保存“当前诗名”：详情请求的完成顺序不一定与列表顺序一致，全局变量会被后面发出/先返回的请求覆盖，导致名称与正文错配；每个请求自己带 `meta` 才可靠。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整Item只在 `parse_detail()` 末尾 `yield item` 一次；第二阶段列表回调末尾的 `yield item` 已删除，改为 `yield scrapy.Request(...)`，否则会同时输出10条无正文和10条有正文记录。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。`images/stage3_request_meta.png`

![images/stage3_request_meta.png](images/stage3_request_meta.png)

### 2. 正文与JSON核对

- 正文XPath：`string((//div[@class='contson'])[1])`（页面有多个 `contson`，取第一个即正文容器）。
- 使用 `string(...)` 的原因：`string()` 把该节点及其所有后代文字合并为一个字符串，因此 `<br>` 前后的两句诗都会取到；若只取 `text()`，会漏掉 `<br>` 后的后半首。
- 正文清洗去掉哪些字符，保留哪些内容：只去掉 `\n` 换行和半角空格；保留全部标点、诗句内容以及网站给出的异文注释，如“山中送别”中的 `(明年一作：年年)`。
- JSON路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_detail.json`
- 实际记录数、缺失数、不同名称数量：10条；三个字段缺失数均为0；不同名称数量10。

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 正确（元稹） | 完整 | 都保留：“寥落古行宫，宫花寂寞红。”+“白头宫女在，闲坐说玄宗。” | 无差异 |
| 自选：问刘十九 | 正确（白居易） | 完整 | 都保留：“绿蚁新醅酒，红泥小火炉。”+“晚来天欲雪，能饮一杯无？” | 无差异 |
| 自选：山中送别 | 正确（王维） | 完整 | 都保留：“山中相送罢，日暮掩柴扉。”+“春草明年绿，王孙归不归？” | 异文注释“(明年一作：年年)”按要求保留 |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。`images/stage3_content_compare.png`

![images/stage3_content_compare.png](images/stage3_content_compare（1）.png)
![images/stage3_content_compare.png](images/stage3_content_compare（2）.png)
![images/stage3_content_compare.png](images/stage3_content_compare（3）.png)
![images/stage3_content_compare.png](images/stage3_content_compare（4）.png)
## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | `mysql` | 课程Docker网络中的MySQL服务名 |
| port | 3306 | 容器网络内的MySQL端口 |
| user | `student` | 课程已有教学账号 |
| password | ****** | 课程教学账号密码（settings.py 中按教材值填写，报告与截图均打码） |
| database | `smartpark_lab` | 课程已有教学数据库 |

- 为什么host使用服务名而不是localhost：Docker 中 `localhost` 指向当前工作区容器自己，MySQL 运行在另一个容器中；同一 Docker 网络按服务名 `mysql` 解析到数据库容器，Windows 本机也不需要开放3306。
- 建表执行结果；已有表是否保留：`CREATE TABLE IF NOT EXISTS tangshi` 执行成功，首次建表时表中0条（最终本轮入库前为10条）；`IF NOT EXISTS` 保证已有表和数据被保留，没有清表。
- 表中id的作用：`INT PRIMARY KEY AUTO_INCREMENT` 自增主键，INSERT 时不用填写，用来唯一标识每条记录，也用于按 `id DESC` 取最后10条核对。

**截图：** 配置（密码打码）、建表及本轮入库前条数。`images/stage4_db_config.png`

![images/stage4_db_config.png](images/stage4_db_config（1）.png)
![images/stage4_db_config.png](images/stage4_db_config（2）.png)
![images/stage4_db_config.png](images/stage4_db_config（3）.png)

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`，爬虫启动时只建立一次连接和游标。
- 单条数据在哪个方法处理：`process_item()`，每收到一条完整Item执行一次 INSERT。
- 管道类怎样在settings.py中启用：`ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，替换原来的空字典，文件中没有第二个覆盖定义。
- `commit()` 和 `return item` 分别有什么作用：`commit()` 把本条 INSERT 真正提交到数据库；`return item` 把处理后的Item交还给Scrapy，后面的JSON导出仍能拿到它。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第1个 |
| author | `item["author"]` | 第2个 |
| content | `item["content"]` | 第3个 |

**截图：** 管道代码、参数化SQL及启用配置。`images/stage4_db_config.png`

![images/stage4_db_config.png](images/stage4_db_config.png)

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4b.log`（首次运行日志为 `logs/phase4.log`，两次均为单次完整运行）
- 入库前条数：10
- 入库后条数：20
- 本轮新增条数：10
- 本轮JSON路径和条数：`/home/pwuser/workspace/lab04/shici/data/tangshi_mysql.json`，10条
- 最后10条数据库记录与JSON是否逐字段一致：一致。两边按 `(name, author, content)` 组成元组后 `sorted()` 比较通过，`assert sorted(db_rows) == sorted(json_rows)` 未报错；排序是为了消除请求完成顺序差异。
- 是否出现ERROR或弃用警告，分别怎样处理：`logs/phase4.log` 与 `logs/phase4b.log` 均无ERROR；各有3条 `ScrapyDeprecationWarning`，分别是 `MySQLPipeline.open_spider/process_item/close_spider()` 带 `spider` 参数。按教材框架保留当前签名，Scrapy 2.19 仍可正常运行，不影响本轮入库；日志中已记录，若将来版本真正移除该参数再改用 `from_crawler()`。
- 若误运行多次、站点变化或未达到10条，如实说明：首次入库运行前表为0条，运行后为10条。整理报告时在 JupyterLab 中于入库之后误重跑了「数据库准备」单元，`before_count` 被重新记为10，随后核对显示“入库前10、入库后10、新增0”并触发 `assert` 失败；这不是爬虫或数据库错误，只是核对前提被破坏。为在新的合法前提下得到真实验证，以该 `before_count=10` 作为本轮入库前快照，再完整运行一次阶段四爬虫（`logs/phase4b.log`），表由10增至20，本轮新增10条，最后10条与新导出的 JSON 逐字段一致。两次运行都完整、日志都保留，没有清表凑数量。第二阶段也曾因站点 502/530 出现两次0条失败，记录保留在 `logs/phase2.log`，恢复后重跑得到10条。

**截图：** 前后计数与逐字段比较结果。`images/stage4_verify.png`

![images/stage4_verify.png](images/stage4_verify（1）.png)
![images/stage4_verify.png](images/stage4_verify（2）.png)
![images/stage4_verify.png](images/stage4_verify（3）.png)
## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：`response.xpath("//div[@class='typecont']/span")[:10]` 在整张列表页中定位所有诗词节点，得到10个 `span`；随后循环里 `row.xpath("a/text()")` 和 `row.xpath("text()")` 只在当前 `row` 这一个 `span` 内取值。`response` 的搜索范围是整页，`row` 的范围是单个节点；如果每次都从 `response` 取第一条，10条结果会全是同一首诗。这也解释了作者要写 `row.xpath("text()")`：作者是 `span` 的直接文本，而不是 `a` 的子文本。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：列表回调中先创建 `ShiciItem` 填入 `name`、`author`，再读取 `a/@href` 并拼上域名；然后 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`，把这个Item挂在请求的 `meta["kk"]` 上一起交给Scrapy调度。详情页响应回来后，`parse_detail()` 用 `item = response.meta["kk"]` 原样取回属于这一条请求的Item，补上 `content`，最后在 `parse_detail()` 末尾 `yield item` 输出完整Item。列表回调中原来的 `yield item` 已删除，所以不会输出缺少正文的半成品。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：正文XPath 是 `string((//div[@class='contson'])[1])`。`string()` 会把匹配节点及其后代的所有文字拼成一个字符串，因此 `<br>` 前后的诗句都在结果里；如果写成 `contson/text()`，通常只能拿到 `<br>` 前的文字。验证方式有两种：一是直接看真实详情页HTML，如“行宫”的 `<div class="contson" id="contson45c396367f59">寥落古行宫，宫花寂寞红。<br>白头宫女在，闲坐说玄宗。</div>`；二是在 Notebook 的详情JSON核对单元打印全部10首 `content`，逐字对照“行宫”“问刘十九”“山中送别”三首的网页与结果，确认两句都保留且异文注释未被误删。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：`values = (item["name"], item["author"], item["content"])` 与 `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)` 按位置一一对应：第1个值给 `name`、第2个给 `author`、第3个给 `content`；`execute(sql, values)` 用参数化方式传入，不手工拼接诗词文字，随后 `commit()` 提交。Scrapy 一次运行内的请求去重只作用于这次运行的调度队列，MySQL 本身不会因为同名诗词就自动去重（表里也没有唯一约束），所以重复运行爬虫会再次执行10条 INSERT，产生重复记录。`-O` 只覆盖同名的导出文件（JSON/CSV），不会清空数据库表，因此本实验用“入库前计数 + 入库后计数”来核对本轮新增数量。


