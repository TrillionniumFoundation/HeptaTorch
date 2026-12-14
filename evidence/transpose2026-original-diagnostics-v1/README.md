# 原转置比较失败的只读诊断

原2026运行[49397953010](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49397953010)和原2044运行[49404769628](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49404769628)均已completed/failure，step18实际完成168912字段比较后返回FAIL_OBSERVATION_DIFFERENCES；原2044的19–21三个AD步骤均跳过。

[完整源码审阅](complete-source-review.json)保留五件执行文件、固定原artifact身份、完整两父变换和原SDK；[ROOT静态结果](root-static-result.json)实际复算逐字相同。[独立审阅](independent-peer.json)与[ROOT审阅](root-review.json)明确新诊断尚未执行的边界。[原2026日志](original2026-job.log)、[原终态API](original2026-terminal-api.json)、[原下载失败](original-download-failure.json)、[原2044日志](original2044-job.log)与[原终态API](original2044-terminal-api.json)分别保留原身份。

[工作流](../../.github/workflows/transpose2026-original-diagnostics.yml)只读固定原2026 artifact16818827068，完整验证1220869773字节ZIP和全TAR，再传回六个指定原报告／观察文件及四份来源记录。完整分块有索引、offset、part SHA与whole SHA；原值不变。ZIP正文、原具体差异和新诊断CI结果在发布此入口时仍待回收。

[完整接收器](receiver.js)逐块重建并核对所有原字节、原run/head/artifact、比较摘要及输入报告SHA，不执行HIA、Torch或比较器。原source/ELF不得授予新修复映像资格。
