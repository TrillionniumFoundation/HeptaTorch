# HIA 全量重写：当前推进状态

本页按已经读取的实际结果更新。代码基线为 [eb5bed81](https://github.com/TrillionniumFoundation/HeptaTorch/commit/eb5bed810a88357ba7877843e1e50f2ea311b398)，开发分支为 `hia/continuation-20261215`。本页替换的较早阶段记录仍完整保留在 [5997e027 的原状态页](https://github.com/TrillionniumFoundation/HeptaTorch/blob/5997e027e3919dfb60bc589aa0748edbd53e4160/docs/active-continuation-status.md)；已有失败记录和原始证据没有改写。

## 完整目标与实际进展

目标仍是完整 HIA 实现 PyTorch。固定目标为 **2,590 个 native 声明、688 个导数声明、17 个完整子系统合同**。[完整账本](../compatibility/full-acceptance.json) 仍为 `HOLD`，`whole_pytorch_rewrite_complete=false`；[完整验证器注册表](../tools/acceptance_contracts.py) 的 `VERIFIERS` 仍为空，因此完整合同闭合计数仍为 **0/2,590、0/688、0/17**。下面的源码验证与有限原生结果分别记录其镜像和范围。

当前工作已经推进到 4,019 core 函数、4,047 native definitions、64 个 HIA 单元的候选。两个新的 HIA 修复分别针对标量查询的 Owner 稳定性，以及 tracked leaf 自身作为 gradient seed 时的 Storage 别名。两个候选仍分别构建和验证，尚未把它们当作同一张已通过全部测试的镜像。

## 已完成的实际执行

| 范围 | 实际结果 | 完整记录与边界 |
| --- | --- | --- |
| 当前 integer-axis / sum / mean 161 | [运行 51316917400](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51316917400) 的原 collector 与最终原始验收步骤成功；验收代码要求 161 案例在两冷 native 上共 322 次比较、18 controls、22 空 Owner 证明 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/current-integer161-native/5a1246c76ad92c2d49feb3d9b989879fb5e3084c/root-actual-native-findings.json)。原数值谓词在 CI 完整执行；root 收到 32 个完整输出，较大的 collection 与最终 join 只收到完整身份索引，没有在 root 再计算这些大报告。该结果不转移到新的 Owner 镜像。 |
| Private 分配容量及原 finite gate | [运行 51330807663](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51330807663) 在同一新作业内完成两冷原生采集和原 gate 纯读回；四组 confirming triples、12 个 confirming private processes 通过 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/private-allocation-module-receipt/1cda80f5191f5b4359c631fb99a2b212b037157e/root-actual-finite-findings.json)。59 个完整输出已保存。失败后的 699,024 字节 Owner 回滚、成功的 1,223,312 字节 Owner 和原始输入/EOF/清理检查在 CI 保持完整；大 join 与部分 raw 文件在 root 只有身份索引。 |
| Owner 独立源码验证 | [运行 51326205345](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51326205345) 成功 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/scalar-index-owner-source/68b08bb154d7db07f16b7b1cc2c067b183bf2d50/root-actual-source-findings.json)：99 个输入、11 个 Python 源及完整分类/拒绝控制。属于 SOURCE，不是新 native 数值资格。 |
| Owner 共同构建及管线源码验证 | [运行 51331113942](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51331113942) 成功 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/scalar-index-owner-pipeline-source/9400f905fb0b2e5aeadd51f72e40e2e2ea258eba/root-actual-source-findings.json)：416 个输入、139 个 Python 源、7 个真实模块导入、95 项 Owner SOURCE 控制与两项真实错误输入拒绝。 |
| 当前公共 Owner canonical SOURCE | [运行 51335408894](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51335408894) 成功 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/scalar-index-owner-canonical-source/fe54aa585b0d8e035476c774e53a831e394ddf78/root-actual-source-findings.json)：552 个输入、215 个 Python 源、75 组标量行为 SOURCE 检查与 14 项终态来源 SOURCE 控制。未执行真实 Runtime/Tensor/native/Torch 数值测试。 |
| 停止后失败诊断程序 | [运行 51328179516](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51328179516) 成功 | 原 EventJournal writer、完整文件 I/O、28 项控制及两项输出控制通过。新的 Owner collector 身份必须重新绑定并执行这一完整 SOURCE；旧程序的成功不会自动覆盖新的 producer 配置。 |

上述 Private 纯读回报告中的 `actual_native=false` 表示读回程序没有新启 native 子进程；同作业内先前执行的两冷原生采集另有其完整进程记录。这两个阶段保持区分。

## Owner 查询修复与接口绑定

原七组联合运行 [51302350750](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51302350750) 有四组 collector 失败。已收到的标量整数案例显示：数值读取完成后，原 Owner 稳定性断言拒绝了查询引起的状态变化。其他 mean 失败仍须由相应完整诊断定位，不能据此认定它们与标量失败同因。

[Owner HIA 候选](../continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta) 为 `c7cc035d`。修复对无梯度 Bool/I64 查询保留原 Owner 的条件是：原始与试运行 Owner 的总长度及每一个字节相同；真正修改状态时仍走原提交路径。F32 AD 历史路径和原数值条件保持。其 64 单元清单为 `d8aace08`，来源组件为 `4452cdd9`。

已推送的接口整合：

- [当前公共 Runtime 与 canonical SOURCE](../continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/root-canonical-source-publication-review.json)：保留当前 integer-axis 和 scalar-index 方法；只修改 Runtime 装载/保存的显式来源绑定。原 11-parent 验证器先完整执行，再验证 Owner successor。
- [核心 collector 与七组原生适配器](../continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/root-core-adapter-publication-review.json)：提交 `1dde2ea4`。18 个生产/推导文件，453 路径闭合；14 组完整源码正反还原。七份适配器使用相同的 2,586 字节来源 helper，其余 63 个适配器方法保持。原 Owner 字节、长度、live、CAS、journal frame、生命周期与 EOF 条件保持。
- [四组公共数值 collector](../continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/root-numeric-publication-review.json)：提交 `5997e027`。17 个文件，591 路径闭合；四个 driver 和四个 fixture 共 107 处固定修改，scalar API 另有三处修改，均完整正反还原。原数值 suite、比较器、164/29 两个不同人口及五/四空 Owner 范围保持。

核心/公共绑定已经发布，但新的六个完整 collector 程序 SOURCE、七份实际适配器导入与拒绝控制，以及同一新镜像上的七组原生执行仍待完成。两个旧 SOURCE 输入集合中较大的 official-wheel manifest 在 root 复用已成功 CI 的精确完整身份记录；新的 SOURCE 必须重新完整读取该文件。

当前七路 collector SOURCE [运行 51345460940](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51345460940) 已通过：[完整证据](../continuation/actual_collector_terminal_recovery_v1/owner-seven-collector-source/21ee0774463e08a7c730886cf0798068e97cc7a3/root-actual-findings.json) 记录615个输入、248个 Python 源、七个 SOURCE 进程、六个原监督器 smoke、23条完整还原路线、96项序列化控制、21项适配器控制和16项 fixture 控制。root 收到25个完整输出及17个身份索引；大子报告只在 CI 完整读回，不宣称已在root整读。当前 producer 诊断 SOURCE [运行 51346939140](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51346939140) 也已通过原28+2控制和4组当前 producer 绑定，[16个完整输出](../continuation/actual_collector_terminal_recovery_v1/owner-stopped-diagnostic-source/ae73cc292fb5e01ac617d642996a01d6e1c54c9d/root-actual-findings.json) 已保存。仍需将 SOURCE 的真实输出目录与原 native collector 路径契约对齐，在同一新作业内再次执行后，运行七组原生数值测试。

## self-seed Storage 修复

原 [bf7 OwnedLeaf 运行](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51314948843) 的 54 项主比较步骤通过，后续压力比较失败。root 已保存 [111 个完整输出及全部 64 个冷执行案例文件](../continuation/actual_collector_terminal_recovery_v1/permute-owned-leaf-native/bf7f86961bbb897d2275b51d01e0082a70f91fad/root-complete-decoded-inventory.json)。已完整收到的案例 7 与 13 在两侧 native 冷执行中保留了 leaf/seed/gradient 的 Storage 别名，而固定 Torch 的首次 gradient Storage 独立；该观察不替代未在 root 整读的旧大型比较报告。

提交 [00933b31](https://github.com/TrillionniumFoundation/HeptaTorch/commit/00933b317524e024291cb3cc05d99c86002ed2c4) 发布 [self-seed HIA 修复及 SOURCE 门](../continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/root-source-publication-review.json)。只改 `f64permute_seed_v1` 的三处源码；同单元其他 101 个函数及其他 63 单元保持。仅当 tracked leaf 没有已有 gradient binding，且原 seed handle 等于经过验证的 view base handle 时，调用原 `f64ad_seed(seed, seed)` 获得独立 Storage。相同 Storage 的不同 handle、独立 tracked seed 和已绑定 gradient 不进入该新分支。

原失败镜像是 **4,010 core / 4,038 definitions**；本次选择的当前父镜像是 **4,019 / 4,047**。两者共有完整 unit41 和 2,242 字节原 seed 函数，但不是同一完整镜像。[明确来源记录](../continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-image-ancestry.json) 保存这个区别。当前 self-seed 候选保持旧 Owner，不包含上面的 c7 Owner 候选。

初次 SOURCE 的汇总记录错误地包含28个支持函数，已修正为4019个 core 的精确汇总。第二次 [运行 51343714238](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51343714238) 已通过107个输入和12+2个 Python 编译，但新支持单元控制错误地要求不同模块的局部名称全局唯一。[完整失败记录](../continuation/actual_collector_terminal_recovery_v1/self-seed-storage-source/fe7497e6eb3a23cc1b78d4b7d87d3defacf993fe/root-actual-findings.json) 保留该失败；root独立核对64个完整单元，确认6个合法同名函数、4047个模块限定定义与4041个全局不同名称。

[作用域修正](../continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-support-scope-fix-v1/root-module-scope-source-review.json) 已在 `eb5bed81` 推送。它只修正新增SOURCE控制，严格验证 `(module,name)` 与完整函数字节，并要求原解析器拒绝错误的4047函数扁平拼接。109个完整输入、13+2个 Python、24个未改变区域和全部正反还原已经核对；HIA候选及原16+10控制保持。新 SOURCE [运行 51348633346](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51348633346) 在本页更新时尚未收取终态。其后必须完整执行原54项主测试、16项压力计划、两冷native与两冷reference、32次跨后端及16+16次同后端比较，原Storage/Version/Owner和资源限制保持。

## 优化器剩余阻塞

修正后的 SOURCE 已通过原35、原32、新18项phase控制和两项输出控制。当前原生运行 [51332494702](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51332494702) 已完成，[完整结果](../continuation/actual_collector_terminal_recovery_v1/optimizer-native-phase/5a4e3dee8516bbdf9b428a72b7f9bccafd69bcb9/root-actual-findings.json) 为**比较失败**：两个原生进程分别约507.16和500.15秒，均在原600秒内完成全部30例并正常退出；固定Torch进程亦正常退出。原监督器未超时、未强制清理。两份完整126事件phase记录确认30个case结束与4个Owner范围完成。

两组native-to-reference比较都在 `typed-mixed-ordered-failure` 被原精确比较器拒绝。root已整读stderr、三个runner、完整原始输出custody及phase记录；较大的完整人口/比较报告仍只有身份索引，未据此宣布其余全部数值通过。[新的原文件恢复包](../continuation/native_failure_report_recovery_v1/optimizer-phase30-original-cases-v1/README.md) 计划只从这次新artifact读取原90个完整case文件和9个完整比较文件，逐一对照原custody；当前仅发布SOURCE检查，尚未启用archive HTTP读取。旧artifact预算、原失败、原数值谓词保持。

## 公共 isfinite 接口

[新增接口](../continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-tensors.py) 提供 `Tensor.isfinite()` 与包入口，使用原HIA opcode122计算Bool结果，不在Python计算分类值。原199个函数区域、原 `_load/_save` 与所有HIA/Owner字节保持。输出约束包括原形状、独立Storage与Version、无梯度和完整输入元数据不变。

[实际 SOURCE 运行 51347313019](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51347313019) 已通过，[5个完整输出](../continuation/actual_collector_terminal_recovery_v1/public-isfinite-frontend-source/0d8ed27e77a8a306978f780c2345241c8300af7d/root-actual-findings.json) 记录48个源、30个Python、45项真实候选方法/显式transport fixture控制、两份完整包导入、两项真实文件与两项输出控制。该结果没有构造原生Runtime或Tensor；独立当前准入profile及新HIA/Torch有限比较仍在推进。

## 接下来的执行出口

1. 完成 self-seed 作用域修正的实际SOURCE，再运行当前4019镜像的原54+16全量计划。
2. 完成 Owner 原生目录布局SOURCE及同一作业内复验，在c7镜像运行七组原生collector，并定位其余mean失败。
3. 完成优化器原99文件恢复与真实字段差异定位，修复后重跑原30例和全部比较。
4. 完成 `isfinite` 当前准入继承、完整SOURCE及真实HIA/固定Torch对照。
5. 将通过的明确实现继续合入统一运行时，推进完整声明、导数及17个子系统合同；当前完整账本保持HOLD。
