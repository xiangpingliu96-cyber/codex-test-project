# 本地小吃培训GEO自动化项目 README.md
```markdown
# 本地商家小吃培训GEO自动化系统
## 项目简介
本项目专为小吃培训行业打造一套完整GEO生成式引擎优化自动化工具，基于Python开发，一站式完成关键词采集、客户对话归档、素材批量生成、多平台舆情复盘报表输出，适配凉皮、肉夹馍、面点、早餐、烧烤等全品类小吃培训商家本地获客运营。

## 核心功能
1. **全网关键词实时采集**
    支持百度、知乎、搜狐、头条、网易多搜索渠道抓取小吃培训行业用户搜索词，自动去重、分类存储。
2. **AI对话归档与痛点分析**
    读取历史客户咨询对话，自动识别业务场景（GEO优化、获客咨询、合规风控、运营复盘），统计用户高频提问、引用来源、行业术语占比，输出对话分析报告。
3. **多平台GEO素材批量生成**
    一键批量生成百家号、公众号、小红书、抖音、知乎问答等平台宣传文案，分为获客宣传、行业科普、FAQ答疑三类模板，自动保存Markdown素材文件。
4. **标准化复盘报表导出**
    自动生成每日运营复盘文档，包含关键词统计、素材产出量、客户咨询痛点、渠道来源数据，便于本地运营复盘。
5. **内置Git一键提交工具**
    程序执行完成后可自动将素材、报表提交至Git仓库，留存运营数据版本。

## 目录结构
```
codex-project/
├─ README.md                     # 项目说明文档
└─ geo_snack_training/
   ├─ __init__.py                # 项目标识文件
   ├─ run_all.py                 # 程序一键运行入口
   ├─ config/
   │  └─ settings.json           # 全局配置文件（地域、关键词、渠道、本地目录）
   ├─ src/                       # 核心业务代码
   │  ├─ __init__.py
   │  ├─ config_loader.py        # 配置读取工具
   │  ├─ content_generator.py     # 素材生成模块
   │  ├─ dialogue_analyzer.py     # 对话归档分析模块
   │  ├─ git_submit.py           # Git自动提交工具
   │  ├─ local_file_analyzer.py  # 本地文件读取工具
   │  ├─ realtime_crawler.py      # 关键词爬虫模块
   │  ├─ report_builder.py       # 复盘报表生成模块
   │  └─ text_utils.py           # 文本处理通用工具
   ├─ data/
   │  └─ materials/              # 自动生成的各平台GEO素材md文件
   └─ reports/                   # 自动输出每日复盘报表
```

## 环境依赖
项目仅使用Python标准库，无需额外安装第三方包，Python 3.9及以上版本均可直接运行。

## 配置说明（config/settings.json）
### 核心可配置项
1. `regions`：目标运营城市，内置西安、郑州、成都、武汉、石家庄等多地，可自行增删；
2. `seed_keywords`：小吃培训基础关键词库，包含凉皮培训、肉夹馍培训、摆摊小吃等行业词；
3. `crawler_sources`：爬虫抓取渠道，支持主流搜索平台；
4. `local_business_dirs`：本地存放客户资料、运营文案的本地文件夹路径；
5. `snack_categories`：覆盖全部小吃培训品类；
6. `business_terms`：业务统计关键词，用于对话场景分类统计。

## 快速启动
### 1. 基础运行（仅采集+生成素材+输出报表）
在项目根目录执行：
```bash
python geo_snack_training/run_all.py
```

### 2. 运行完成后自动提交代码至Git仓库
```bash
python geo_snack_training/run_all.py --commit
```

### 3. 自动提交并推送远程仓库
```bash
python geo_snack_training/run_all.py --commit --push
```

## 输出文件说明
1. `data/materials/`：每个平台独立生成一份md素材文档，附带素材产出统计汇总表；
2. `data/dialogue_analysis.md`：客户对话全量分析报表，含用户痛点、来源热度、术语占比；
3. `reports/`：每日完整运营复盘总文档，整合采集、素材、咨询全部数据。

## 适用业务场景
1. 小吃培训门店本地线上获客内容批量产出；
2. AI咨询对话数据归档、客户需求复盘；
3. 多平台GEO搜索优化素材自动化生产；
4. 每日运营数据标准化存档，方便复盘、对账、业务调整。

## 仓库地址
https://github.com/xiangpingliu96-cyber/codex-test-project

## 开发者
刘香平 | 星芒草AI数字化工作室
```

### 使用方法
1. 复制上面全部内容；
2. 回到GitHub仓库主页，点击绿色【添加README文件】；
3. 将内容粘贴到编辑框，直接提交保存即可。
