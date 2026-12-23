**中文** | [English](README.en.md)

# 渡口 · 跨境电商 AI 智能经营分析系统

**Cross-border E-commerce AI Analytics**　|　AI 产品经理个人实践 · Level 1

**当 AI 给出正确数字，运营人员就能做出正确判断吗？** 我用 60 条模拟订单测试 SQLBot，再把首答漏项转化为可交互的经营复盘原型。最后用一次真人对照实验检验，现成的 AI 回答能否帮助使用者更快地交出正确结果。

**在线 Demo：** [打开经营复盘原型 →](https://sjiayi093-debug.github.io/cross-border-ecommerce-ai-analytics/)

[看实测](testing/evaluation_report.md) · [读 PRD](docs/PRD.md) · [查看原型源码](design/index.html) · [看对照实验](business-value/review.md) · [技术架构](deployment/status.md)

![渡口离线原型，左侧为国家销售额排名，右侧为个人设计的经营解读和下一项核查](design/market.png)

## 三个结果，三个不同的分母

|要验证的问题|结果|产品判断|
|---|---|---|
|SQLBot 首次回答是否满足全部要求？|[28/30，93.33%](testing/formal_cases.csv)。24 道数值题计算正确，6 道异常题合理拒答|E07 漏趋势与峰值，E15 漏经营建议。将计算正确和任务完成分别评分|
|设计是否能走通？|[11/11 条历史问题可回放](design/checks.json)|提供指标切换、日期覆盖说明、SQL 核查和安全改问。没有重测线上模型|
|人拿到正确参考值后能否答好？|[一人三题](business-value/scores.json)，人工表格 1/3 正确，历史回答辅助 0/3 正确|**未达到质量保持条件。** 暂不推荐据此推广|

两轮提交用时分别为 213.229 秒和 58.996 秒，缩短 72.33%。第一题贡献了 82.19% 的时间差，两轮没有共同答对的题。固定顺序、重复题目和单人样本限制了结论。不能据此宣称等质量提速、因果关系或商业收益。辅助组使用 SQLBot 的历史数值，未使用原型的预写解读。

## 从问题到设计

|真实观察|设计决定|如何复核|
|---|---|---|
|日本销售额第一，韩国利润率第一。E15 首答给出了表格，漏了分析|把规模与效率分开，并提示检查成本构成|[核查界面](design/verify.png) · [历史 SQL 与返回](testing/evidence/records.json)|
|E07 覆盖 55 个自然日，只有 35 天有订单|标记补零日，月度变化同时显示样本范围|[原图](screenshots/round1/E07.png) · [趋势方案](design/trend.png)|
|数据没有年龄或性别，无法回答细分客群问题|保留拒答，改问前说明替代指标的局限|[异常路径](design/missing.png) · [窄屏演示](design/mobile.png)|

[市场、竞品与需求](research/stage3.md)依据官方资料和本地测试。用户画像为待验证假设，未开展用户访谈。实验中，辅助轮全表销量题最后一次只汇总了 6 行。下一项值得验证的设计是提交前对照题目和筛选范围，现有日志不足以确定错误原因。

## 本地体验

下载完整项目并解压。GitHub 文件页展示源码，请在电脑浏览器直接打开以下 HTML 文件。两个页面均可离线运行，无需账户、模型密钥或 Docker。

1. [经营复盘原型](design/index.html)　选择「市场表现」→「利润率」→「核查依据」，检查韩国排名及原始 SQL。再试「每日趋势」和「缺失字段」。仅支持固定问题，新增解读均为预写示例。
2. [实验工具](business-value/trial.html)　手动筛选表格，再核对历史回答。完成后可自行下载新记录。新版导出相对毫秒和操作事件。个人作答仅保存在本地，不要提交至公开仓库。

## 证据与复现

[模拟工作簿](data/sqlbot_sales_demo.xlsx)包含 60 个唯一订单、10 个字段。金额币种未知，利润仅扣商品成本和物流费用。日期以文本导入。[部署核验](deployment/S1-002.json)和[技术说明](deployment/status.md)记录测试环境与模型链路的证据边界。

在项目根目录使用 Python 3.11 或更高版本和 openpyxl 3.1.5。已有依赖时直接运行以下只读命令，复算不调用模型。

```bash
python3 scripts/check_sales.py
python3 scripts/verify_stage2.py
python3 scripts/score_trial.py
```

- 第一条应得到 649 件、销售额 42,480、利润 17,987。
- 第二条核对 [30 题基准](testing/formal_expected.json)及[测试工作簿](testing/test_results.xlsx)。首轮十题是其中子集。文字和图表的判定包含人工审阅。
- 第三条从工作簿及[六次作答](business-value/trial.json)重算，结果可与[冻结评分](business-value/scores.json)对照。按每小时 30 元计算的费用仅为情景估算，历史模型账单未知。

### 如何为新记录评分

在项目根目录运行下面的命令，把引号中的示例路径换成实际下载的 JSON 路径。路径含空格时保留引号。

```bash
python3 scripts/score_trial.py "/path/to/S5-trial-example.json"
```

不带路径时复核第五阶段的冻结记录。指定路径时只读取该文件，结果输出到终端，不会覆盖历史作答或评分。脚本接受同一模拟工作簿、同一六题顺序的两种记录。新版用 `offset_ms` 表示从首题开始的相对毫秒，旧版 `at` 为带时区的 ISO 时间，仅在内存中换算。不要混用字段。跳过算错，E28 两个数字都须正确。输出中的 `scenario_only` 只是假设费率下的推算。

### 核查首轮标准图表

[首轮用例](testing/test_cases_round1.csv)与[标准答案](testing/expected_results.json)中的对照图位于同级 charts 目录，均由模拟数据计算生成，区别于 SQLBot 原始返回截图。首轮文件中的 Pending 为设计时状态，执行结果见正式评估。

[经营总览](testing/charts/totals.png) · [国家销售额](testing/charts/countries.png) · [商品销量](testing/charts/products.png) · [利润率](testing/charts/rates.png) · [每日趋势](testing/charts/daily.png)

## 贡献与边界

- **个人负责**　业务选题、本地部署实践、问题与验收标准、设计取舍、真人作答及阶段验收。
- **SQLBot 社区版 1.10.4 与 DeepSeek**　提供原有问数、SQL 生成、查询结果和图表。此项目不包含 SQLBot 源码或模型服务。
- **Codex 辅助**　资料查证、脚本与交互页面实现、浏览器检查、文档整理和数据复算。个人设计页面未接入线上系统。

发布候选副本隐去真人及历史模型记录的绝对时刻，保留相对时间、用时、题目、作答和失败结果。原始证据及管理归档保留在本地。
