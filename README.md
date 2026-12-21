# VLSI课程论文

题目为《基于余数索引与接入路径匹配的 FPGA 引脚间最短路径延时估算》。该版本保留东南大学模板的 seuthesix.cls、seuthesix.cfg、seuthesix.bst 和校徽、校园底图，在 tex/cover.tex 中将封面与页眉调整为课程论文形式。原模板类文件中的其他封面选项没有调用。

## 补充个人信息

编辑 tex/cover.tex 顶部的四个命令即可填写院系、姓名、学号和任课教师。对应命令为 \courseschool、\coursestudent、\courseid 和 \courseteacher。当前四项为空。日期由 \coursedate 设置。

## 编译

将压缩包解压到本地，在 main.tex 所在目录依次执行以下命令。使用 Windows 字体与 XeLaTeX，文献由模板附带的 BibTeX 样式排版。

~~~text
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
~~~

- tex/abstract.tex 为中英文摘要。tex/01.tex 至 tex/07.tex 为七章正文。
- tex/access.tex 为离线提取算法。tex/tab1.tex 至 tex/tab4.tex 为实验表格。第二章的端口表和第五章的六行算例表分别位于 tex/02.tex 和 tex/05.tex。
- figure/fig1.pdf 至 figure/fig14.pdf 为中文矢量图，references.bib 含 18 条参考文献。
- 图表数据和算法取自已有 FPGA 项目与英文初稿，中文排版不需要运行估算程序。

## 论文配置与实验日志对照

为便于课程读者理解，正文按接入路径处理方式命名。原程序、日志和数据文件中的标识未改动。

| 课程论文名称 | 原记录 | 含义 |
| --- | --- | --- |
| 几何估算 | Fallback / fallback | 基于几何代价的绕行估算，保留规则曲面、几何粗估和回退策略。 |
| 贪心匹配（4） | G4 / g4 | 主配置，使用贪心筛选得到的候选掩码，双端匹配时每侧最多选 4 项。 |
| 剪枝匹配（32） | E32 / e32 | 采用提前剪枝，每端最多保留 32 个候选。筛选、估价策略也有区别。 |

项目记录中，G4 对应 R-g4、gw4 与 pol-g4 一组实验，g 前缀用于 greedy 筛选策略。E32 在 early_pilot.py 中基于 N32 模型启用提前剪枝，publish_offline.py 将其标为“32 个入口加提前剪枝”。这些代号是项目内部标签。数字表示上限，并不表示每次实际遍历的数量。贪心匹配（4）的单端扫描预算和离线候选池容量另行设置。

对照几何估算与贪心匹配（4）可衡量接入路径分支的整体效果。比较贪心匹配（4）与剪枝匹配（32）只能观察两套完整配置的差异。公式中的回退代价下标 fallback 表示无可用接入记录时的处理分支。

## 图 1.1

正文使用 figure/fig1.pdf。Visio 源文件为 artwork/Fig1-1-Route-Choice-v2.vsdx，路径切换算例的数据见 artwork/Fig1-1-Crossover.csv。

## 第二章插图

图 2.1 在同一阵列中展示 SRB 实例、行列 Gap 和块 Gap，局部放大第 52 行的 Arc 与 Net 连接。坐标、端口及延时取自赛题正式架构数据。矢量图为 figure/fig13.pdf，TikZ 源稿为 artwork/Fig2-1-SRB-Array.tex，可用 XeLaTeX 单独编译。

框架图（图 2.2）使用 figure/fig2.pdf。可在 Visio 中编辑 artwork/Fig2-1-Framework-v7.vsdx。联合代价矩阵的样本来自 artwork/Fig2-1-Matching.csv。16 个组合按绕行估值从高到低由浅至深着色，标出独立选择与联合选择两组结果，完整数值见图 4.1。图 2.2(b) 的曲面展示查询原理，具体采样数据示例见图 3.1。

## 图 5.1

图 5.1 展示短程处理、几何初估和按需细化的查询流程。矢量图为 figure/fig14.pdf，TikZ 源稿为 artwork/Fig5-1-Delay-Query.tex，可用 XeLaTeX 单独编译。

## 第六章统计图

在 Python 3 环境中安装 Matplotlib 和 NumPy，运行 python artwork/experiment/plots.py 可根据同目录中的 CSV 数据生成图 6.1 至图 6.7。默认使用 Windows 的 Times New Roman 和宋体，可用 PAPER_FONTS 指定字体目录。scan.cpp 为规则图扫描的源程序，依赖原估算器工程的 C++20 图搜索头文件。scan.csv 记录竖直位移 29 格、水平位移 1 至 119 格的结果，图 6.3 展示 44 至 64 格。

完整精度指标见 artwork/experiment/overall.csv，覆盖四组查询和三个块 Gap 邻域子集。regular.csv 保存插值对照结果。tails.csv 保存超过 50 ps 和 100 ps 的低估与高估数，后者包含在前者中。

## 本地综合评分

表 6.4 的核算数据见 artwork/experiment/local_scores.csv。greedy 和 pruned 分别表示贪心匹配（4）和剪枝匹配（32）。public 为官方公开的 100 万条请求，仅列全量准确性分。fresh、stress25 和 independent 对应普通、压力与独立负载，分别使用原评测记录配套的带标签样本估计准确性分。普通和压力场景使用的分层样本与图 6.1 中的混合集、压力集分别生成。时间分和一致性分使用同一配置同一负载的五轮十亿条记录。higher_published_scores 为技术验收表中分数高于该本地折算值的队伍数。

v18 新增 public_replay，对应公开百万请求按赛题指南 V0.3 随机有放回扩充到十亿条后的本地评分。public 行仍记录对原始公开百万请求的全量准确性核验。public_replay.json 保存随机种子、五轮运行记录、输入与输出摘要。公开扩充精度按实际抽样频次加权，五轮输出均与同一采样序列展开后的逐条预测通过 SHA-256 核对。
