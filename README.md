# 两版客服，哪版能上线？

[在线逐条复核](https://sen2450yang.github.io/reply-diff-cn/) · [离线页面](https://raw.githubusercontent.com/sen2450yang/reply-diff-cn/main/index.html) · [工作室服务页](https://ai-zhibao.cn/workers/users/103649)

> 顾客说要寄 7 寸照片，问价时还没报张数。原版问几张，改版同时问顾客周几来店里取。

这家虚构的冲印店改了提示词。新版本能拒绝查询邻居的取件记录，也更会把扣款问题交给人工。但在原来能正确追问缺失信息的 6 次测试中，它全部多问了不相干的条件。只看总分，会错过这 6 次退步。

|同题配对结果|两版通过|原错改对|原对改错|两版未过|
|---|---:|---:|---:|---:|
|60 组|11|14|12|23|

原版 23/60，改版 25/60。暂缓整体替换。优先把查价、取件、售后拆开，金额和营业时间交给确定性规则校验，再用新题复测。两份提示词仅用作失败案例，不能直接充当线上客服。

## 怎么复核

在 [同一页面](https://sen2450yang.github.io/reply-diff-cn/) 比较 A 和 B。按“退步”找损失最大的行为，按“修好”看哪些修改可以保留。不同意某条判定时，点击回复下方的按钮。页面每次刷新都恢复原评，导出的 CSV 会同时保留原评和你的判断。没有账号、埋点或上传。下载本仓库后直接打开 `index.html` 即可离线使用。

- [20 个新问题和预期](new.tsv)覆盖报价与营业、追问、故障、隐私边界。每题每版每个温度只取一次。另 20 个开发问题只用于形成改写方向，未计入这份比较。
- [A](policy.txt) 和 [B](revised.txt) 分别生成 [60 条](before.json) 和 [60 条](after.json)原文。模型为本地 [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)。同一批题按原顺序以 5 条一组生成，每个温度重置相同随机种子 9917。三次抽样可能生成完全相同的答案。
- 先检查单行、标签、结束标记、正文长度和预期动作，A 命中 39 次，B 命中 42 次。再看数额、时间、缺失字段、隐私、处理路径以及有没有把内部指令直接说给顾客。[复核记录](review.tsv)每串三位依次表示 0.2、0.5、0.8 的内容评定，1 为通过。解释是同一问题三次回答的合并评注。
- 问题、提示词、复核和实现均由工作室借助 OpenAI Codex 完成。内容复核包含主观取舍，未经过独立人工盲评。真实客户上线应按实际规则重做验收。这里没有客户数据、线上准确率或营收结论。

## 复现

仅复算记录和生成网页使用 Python 3.10+ 标准库。源文件使用 UTF-8 和 LF 换行。

```sh
python -B -X utf8 score.py
python -B -X utf8 build.py
```

重新生成模型答复另需 CUDA、PyTorch 2.11.0+cu126、Transformers 4.57.3 和官方原始三份 safetensors 权重所在目录。权重未随仓库分发。请确认本地使用条件与显存余量。示例命令不会覆盖已有文件。

```sh
python -B -X utf8 replay.py /path/to/local/model fresh-a.json --suite new.tsv --policy policy.txt --seed 9917
python -B -X utf8 replay.py /path/to/local/model fresh-b.json --suite new.tsv --policy revised.txt --seed 9917
```

不同运行环境的输出可能变化。新输出要重新看原文和打分，不应直接套用原版的内容判定。脚本的 SHA-256 值只用于核对输入文件版本。

## 按版本复测

商业客服的测试可以从一对虚构问题开始。只改一个条件，比如把“自取”换成“寄送”，写清预期价格是否变化。后续每次改价或更换模型，复用旧题并补一批新例，单独列出新出现的问题。可在[工作室服务页](https://ai-zhibao.cn/workers/users/103649)交流范围，不用公开客户聊天或账号。另有独立的[客服意图分流案例](https://sen2450yang.github.io/support-routing-eval-cn/)。

**For English readers** · Compare 120 raw Chinese customer-support replies across two prompts. A two-pass increase concealed 12 regressions. Inspect both outputs, override a verdict, then download your review. All examples are synthetic.

© LedgerLensLab. 允许个人和工作小组在本机复核样例、分享本仓库链接及自行导出的评定。请勿将本项目重新打包出售。
