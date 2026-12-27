# R47：字节导入的整数／布尔梯度异常修复

本次修正匹配客户端的 `Session.from_bytes`：对有效字节长度的整数或布尔张量，申请梯度时返回固定参考的 **RuntimeError** 与原消息。旧实现返回 TypeError。无效字节长度仍进入原校验路径，成功构造的原生请求和不支持的浮点／复数梯度准入边界保持。

[完整源码包与还原入口](../tools/current_runtime/byte_import_integer_grad_errors_r47_v1/README.md)包含完整修改后客户端、前后方法体、完整 14 模块身份与逆变换、原始控制和实际终态。[机器可读结果](r47-byte-import-grad-errors.json)绑定全部作业与确切镜像。

## 实际验证

| 范围 | 结果 |
| --- | --- |
| 原 3,043 项完整比较 | **128 匹配、2,915 差异、5,508 字段差异**，实际 exit 1 |
| 与前驱逐案比较 | 仅 3025–3042 共 18 项变化；全部新增匹配；零回退 |
| 类型／rank | bool、uint8、int8、int16、int32、int64；rank1、5、6 |
| 其余观察 | 其余 3,025 项逐字段相同 |
| 原生报文 | 24 批、48 个进程的 96 个请求／响应文件均与前驱逐字相同 |
| 资源记录 | 198,038 帧、12,783 次 Owner 读取保持；16,757 个原件共 489,352,918 字节及 2,799 个输入已完整复核 |
| 独立声明还原 | 实际 exit 0；完整 82 源及两套各 14 客户端还原通过 |

原比较器、24 批和原 1,200 秒预算保持。匹配的拒绝案例仍计为 error，因此 values/errors 仍是 370/2,673，并未把正确异常改算成张量返回值。

本次仅改一个客户端方法，HIA 源码和镜像保持：`380aacfbe2082456de28d0a60d65a5f870c5f2a9185a4b19fbce3ec45dfaedd3`，16,728,064 字节。它沿用 [低阶 Permute 源码增量](r47-lowrank-permute-saved-metadata.md)的确切冷构建；新的客户端已独立跑完原始 3,043 项。此处不授予其他未重跑测试组新资格。

## 使用

```sh
python3 -I -S -B tools/current_runtime/byte_import_integer_grad_errors_r47_v1/materialize.py --output /tmp/heptatorch-byte-import-errors
```

需要同仓的 `lowrank_permute_saved_metadata_r47_v1` 和 `owned_cast_graph_saved_metadata_r47_v1`。本包 30 个文件、775,351 字节，所有远端文件已读回。大规模逐案轨迹仍由原工作区完整索引绑定；本包保留全 18 项变化和实际作业、控制、原件复核摘要。前置只读收集器把差异文件引用误当作内联列表的失败及其修正完整保留，没有重跑或改写原生结果。

当前仍有 2,915 项差异。高阶保存参数、cast 反向传播、其他 dtype 梯度、完整长路径及全部 PyTorch 系统合同继续实施。独立 `tensor(..., requires_grad=True)` 构造器的异常约定未由这个字节导入补丁宣称完成。默认运行时、全量 SOURCE 与全 PyTorch 资格保持原状态。
