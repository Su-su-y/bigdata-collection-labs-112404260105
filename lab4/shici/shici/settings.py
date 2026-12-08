# Scrapy settings for shici project

BOT_NAME = "shici"

SPIDER_MODULES = ["shici.spiders"]
NEWSPIDER_MODULE = "shici.spiders"

ADDONS = {}

# 阶段四启用MySQL入库管道。
ITEM_PIPELINES = {
    "shici.pipelines.MySQLPipeline": 300,
}
ROBOTSTXT_OBEY = False
LOG_LEVEL = "INFO"
FEED_EXPORT_ENCODING = "utf-8"

# 教材练习站对默认Scrapy UA返回403，使用普通浏览器UA（仅本次课堂指定站点）。
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# 并发与延迟沿用自动生成配置。
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

# 课程Docker网络中的数据库配置（单元12才启用管道）。
MYSQL_DB_HOST = "mysql"
MYSQL_DB_PORT = 3306
MYSQL_DB_USER = "student"
MYSQL_DB_PASSWORD = "123456"
MYSQL_DB_NAME = "smartpark_lab"
