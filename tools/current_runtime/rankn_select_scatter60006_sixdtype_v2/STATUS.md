# 六种 dtype 的 select_scatter60006：当前状态

本目录的冻结 README 和 source-lock 保留首次源码阶段原件。本页记录其后同一源码及自身产物的实际进展。

## 实现

源码 `806a554770ce3d90a588411eabe1efc9856610fc` 共 2,387 个 HIA 函数，仅替换 `rankn_select_scatter60006_base_admit` 和 `rankn_select_scatter60006_tensor` 两个完整函数；其余 2,385 个函数、全部 ABI 及路由保持。支持 F32、Bool、I64、F64、F16、BF16 同 dtype 输入。base 保持 CPU noAD、rank1–64、offset0、规范 stride、完整 Storage 和最多 262,144 元素。src 的选择后形状必须相同；不将类型转换、一般 base 布局或 AD 纳入本次已实现域。

选中 Bool 值沿用既有 scatter helper 的 0/1 规范化，未选中 base 字节直接复制。两输入保持；新输出独立。公开 frombuffer 的 02/ff、浮点 NaN 和有符号零已经进入有限原生计划，独立官方原始字节对照继续。

## 已完成的实际验收

| 阶段 | 实际结果 |
| --- | --- |
| SOURCE | 25,302 块、103,094 指令、43 单元；原过程退出 0。50 原文件共 15,262,006 字节完整核验。 |
| 自身 cold | 43 新对象、44 编译／链接过程、135 产物；自身 ELF 9,043,968 字节，SHA256 `75cfdf30f245e32f7883f95d1b59597b16bf1345e4f3f81b319c60f75943f492`。279 原文件共 96,045,792 字节经独立复核，完整 reader 返回逐字相同的绑定结果。 |
| 自身 native | 130 接受配方×2，加 48 独立控制×2，共 356 生命周期：7,200 帧、10,964 Owner、4,284 快照／72,828 字段，5,912 组有向关系／23,648 值；退出 0。 |
| 原 pure | 5,417 完整输出、所有 Owner/CAS、2,631,126,336 回滚比较字节全部消耗；退出 0。 |
| ROOT 独立回查 | 再次只读执行原 pure，2,328,066 字节结果与原报告逐字相同；从六份 Git 载体重组两档，全部 5,462 成员／20,600,993 字节、模式和原整数物理身份逐项核验。 |

原冷构建外层 FIRST／terminal SDK 缺口与原 native 外层响应截断保留；完整内层监督器、退出状态和 stdout／stderr 单独保存。没有用重新运行替造旧过程。

## 源码检查

全部 17 个冻结源输入及 source-lock 已按它们实际读取的相对路径挂接，包括父源、两个原模板、五个既有工具源和两份 review。可在独立的新输出目录执行：

```sh
mkdir -p build
package_root="$(pwd)/tools/current_runtime/rankn_select_scatter60006_sixdtype_v2"
python3 -I -S -B "$package_root/source_gate.py" --root "$package_root" --output "$(pwd)/build/select-scatter60006-sixdtype-source-new"
```

输出目录必须是新的。该命令只重新生成和检查源码；历史 cold 的原物理报告与本次新 SOURCE 报告分别记录。

[完整 SOURCE 记录](../../../evidence/select-scatter60006-sixdtype-source-v2/master.json)、[自身 cold](../../../evidence/select-scatter60006-sixdtype-cold-v2/master.json)、[原生／pure](../../../evidence/select-scatter60006-sixdtype-native-v2/README.md)和[ROOT 复核](../../../evidence/select-scatter60006-sixdtype-root-v2/root-review.json)保留各自完整范围。

独立官方 Version／is_view／Bool 与浮点原始字节、完整 AD、一般布局及完整声明继续。与 F32 slice_scatter 的 combined2393 后继需要自己的新产物和新执行；本页结果不转授。默认 800／15 和完整合同 0／2590、0／688、0／17 保持。
