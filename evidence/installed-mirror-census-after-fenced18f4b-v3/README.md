# 原恢复任务封闭后的当前镜像盘点 v3

旧恢复 job `1a274876ef5-10ced-18f4b` 的历史执行结果仍为 UNKNOWN。其原启动锁下的未来启动已被正向封闭；封闭不声称旧进程已被观察为静止，也不声称撤销了业务效果。原请求不能重放。最初两个 UNKNOWN 管理结果和最终正向结果完整保留。

新只读 job `1a274b66fa2-10ced-192d6` 使用新的输出目录与唯一请求身份。源码从原 188a4 控制器完整推导，仅改变 CFG.out；13 个完整函数全部不变。请求仅改变控制器全文及 idempotency key，仍为 600 秒、100% CPU、1 GiB、Session 120 秒、空 env。

[root-source-review.json](root-source-review.json)、[exact-H-decision.json](exact-H-decision.json)、[original-FIRST.json](original-FIRST.json)、[original-H.json](original-H.json) 和 [root-original-H-review.json](root-original-H-review.json) 保存原证据。ROOT 已独立核对原成功终态、4,287/0 双流及完整原输出页。

原终端报告再次给出 12,567 个预期文件中的 179 个缺项，共 667,696,580 字节；770 个目录以及原 90 个失败输出文件保持检查，两次完整盘点一致。此时完整实体清单与运输片的 ROOT 闭合仍在进行，尚未据此启动新的恢复操作。

源目录 [source/](source/) 包含 9 个完整原件及双向推导。新检查没有修改 installed 目标、归档、原失败输出、SOURCE 或原生结果，不能用旧任务 UNKNOWN 推导成功/失败。
