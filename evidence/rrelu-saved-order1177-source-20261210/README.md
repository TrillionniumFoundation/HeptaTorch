# RReLU Saved 创建次序修复：源码与真实 HIA 入口模型

本增量发布 11 份完整生产文件及原始工具终态。候选源码 SHA256 为 `8f45be4f6194ed03ea720bd9555b0b9481eb7a0b846816a829fd27a18984d166`，父源码为 `9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36`。

## 修复与实际验证

RReLU 的私有 Saved noise 先分配，带梯度的输出后分配，使保存的前驱代次严格小于输出代次。只改变 `native_f32_rrelu` 的分配次序；其余 1,176 个函数、数值循环、RNG、分配器、引用计数、Version 和全部 Saved 审计条件逐字保留。完整函数和双向逆像见[生产目录](../../tools/current_runtime/integrated_activation1177_rrelu_saved_order/README.md)。

[源码预检报告](source-preflight-report.json)与[完整实际终态和输出](actual-source-preflight-terminal-and-output.json)对应任务 `1a2641f49ae-10ced-7ed9`，实际退出 0。模型复现旧失败前的原始 7 帧和完整 699,024 字节 Owner；修复后两个 Saved getter、三次完整审计通过。原有 8 项语义反例全部拒绝，两个生产源码入口共拒绝 16 次，1,145 份完整来源经过原始 800 基线逆向校验。

模型只将明确的内存 I/O 边界实现为宿主操作，实际执行 HIA 分配器、收集器和审计函数。修复源码的新原生映像尚未执行，不能从模型结果获得数值或资源原生资格。

## 原件归档状态

[实际归档终态](actual-complete-archive-terminal-and-output.json)对应任务 `1a264480816-10ced-8234`，实际退出 0。2,835 份原件共 612,938,209 字节，归档 14,367,300 字节，SHA256 `ba02ff9226eeba0335f2ae4c373fde25352f3d6e4f00f86b44f63445f80b8c3f`；完整恢复及逐件比较通过。原生失败、前三次模型失败和后续修复记录均保留。外部官方参考安装没有全体打入归档，不能据此声称可离线重跑参考环境。

这次增量包含生产源码、报告和真实终态；两个归档分卷尚未上传到 GitHub，当前目录还不是完整原件发布。准确范围见[发布状态](publication-status.json)。原生回归须在六项修复的共同候选上重新执行。默认 800 入口保持原值，完整 PyTorch 重写没有完成。
