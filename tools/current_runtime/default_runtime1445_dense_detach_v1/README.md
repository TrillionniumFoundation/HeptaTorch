# Dense typed detach — five complete inactive components

状态：**INACTIVE**。五个组件已写完并通过完整文件身份、逆像和 Python 语法检查；完整执行入口、运行时证据绑定和 SOURCE/native 验证正在接入。本提交没有新的原生运行结果。

## 已实现的行为

| 文件 | 作用 |
| --- | --- |
| `dense_detach_owner.py` | 检查全部八张 Owner 表、每个 84 词描述符和每份仍存活的 Storage；覆盖独立 Tensor 与共享 Storage/Version、必要描述符页分配、填充和释放。 |
| `dense_detach_case.py` | 将三条原拒绝位置接到明确的 detach 后继；使用单独冻结的真实参考观察，检查全部 14 个字段、双向 fill、Version 增长、源释放后的结果存活及 stale 源的整 Owner 回滚。 |
| `half_overlay.py` | 保留完整原 Half239 代码对象和原有后继闭包，在两个明确标签上加入 detach 分派。 |
| `half_terminal.py` | 保留原终态函数全文，追加完整后继分区；两个独立生命周期用例与原 239 条请求分别计数。 |
| `f64_overlay.py` | 保留原 sqrt/arithmetic/neg/view 源码，追加 F64 detach 后继；一个独立生命周期用例与原 87 条请求分别计数。 |

填充检查直接比较整个物理 Owner，只允许参考数据字节和共享 Version 值发生声明的变化。释放检查覆盖全部表、退役描述符和其余存活 Storage，保留原 Owner 验证器对空闲空间结构的检查。

`component-derivation.json` 保留三个整模块的前后文本与逆像，以及 Half/F64 两个完整函数的逐项逆像。F64 的前身全文与原实际输入中的 `b75ba9b30d2615d4d5eb061ae1c1ce36812b8e08da30d8fb697e26404deb3b27` 一致。

## 验证状态与下一步

三个原始输入的固定参考已经单独完成：F16、BF16、F64 共 36 份快照、504 个字段，并观察了双向修改和释放后的存活。[已发布的参考证据](../../../evidence/default1445-dense-detach-reference3-v1/README.md)记录其完整来源。

本次已核五个组件共 57,225 字节的语法，未导入或执行产品模块。完整静态输入还保留早期生成器的语法错误及其明确修正，见[静态输入](../../../evidence/default1445-dense-detach-components-v1/complete-static-input.json)与[root 检查](../../../evidence/default1445-dense-detach-components-v1/root-static-review.json)。

预计 Half 原 239 条请求分为 96 次成功和 143 次拒绝；F64 原 87 条请求分为 28 次成功和 59 次拒绝。这些是后继的验收预期，尚非本提交的实际原生结果。接下来补齐完整原 main 的准入与选定入口续行、真实 SOURCE 负控及精确原生执行绑定。原 Half47/F64_48 整组失败记录保留，未重跑的其他组不会计作新执行。

默认运行时和完整 PyTorch 声明/系统验收状态仍以仓库根说明为准。
