# HIA 全量重写：当前推进状态

开发分支为 [`hia/continuation-20261215`](https://github.com/TrillionniumFoundation/HeptaTorch/tree/hia/continuation-20261215)。本页按对应固定提交、实际作业和完整证据记录进展；较早状态仍保留在提交历史和各自证据目录。源码验证与原生数值验收分别记录。

## 完整目标与实际进展

目标仍是完整 HIA 实现 PyTorch。固定目标为 **2,590 个 native 声明、688 个导数声明、17 个完整子系统合同**。[完整账本](../compatibility/full-acceptance.json) 仍为 `HOLD`，`whole_pytorch_rewrite_complete=false`；[完整验证器注册表](../tools/acceptance_contracts.py) 的 `VERIFIERS` 仍为空，因此完整合同闭合计数仍为 **0/2,590、0/688、0/17**。下面的源码验证与有限原生结果分别记录其镜像和范围。

当前工作已经推进到 4,019 core 函数、4,047 native definitions、64 个 HIA 单元的候选。两个新的 HIA 修复分别针对标量查询的 Owner 稳定性，以及 tracked leaf 自身作为 gradient seed 时的 Storage 别名。两个候选仍分别构建和验证，尚未把它们当作同一张已通过全部测试的镜像。

## Owner 查询修复及七组原生验证

当前 c7 Owner 候选仅在无梯度 Bool/I64 查询的原始与试运行 Owner 长度、全部字节均相同时保留原 Owner；实际状态修改仍走原提交路径。当前公共 Runtime、核心适配器及四组公共 collector 已绑定该候选，原数值、Owner、CAS、journal frame、生命周期与 EOF 条件保持。

[运行 51362401743](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51362401743) 已通过当前 native 路径布局及读回 SOURCE：[完整证据](../continuation/actual_collector_terminal_recovery_v1/owner-helper-boundary-source/3499200283399023aef2aeea575496554b087cca/root-actual-source-finding.json) 保存643项固定输入、262个 Python 源、3段完整内嵌程序，以及7个 SOURCE 进程、6个原监督器 smoke、96项序列化控制、21项适配器控制、16项 fixture 控制、42项原读回控制和5项精确边界控制。源码报告直接生成在原 native 路径，未通过复制或移动适配。

边界修复明确验证：原模块2587字节函数区域等于2586字节函数体加一个换行；三个 join 的完整函数体保持不变。root 保存30个完整输出和19个身份索引；较大报告由 CI 完整读回，索引没有替代其完整内容。

七组 collector 的新 native 激活包已在 [1d5fe93](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1d5fe93acf983924041d0cec6d8dfc7f30d3be63) 推送，[运行51370418068](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51370418068) 正在执行。根端与独立复核均保存完整源码路线及依赖读回；[根端发布审查](../continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native-activation-v1/root-active-release.json) 要求在同作业内重新执行全部前置 SOURCE。验收仍要求同一候选的两次冷构建、7组原 collector、1320次比较、180项控制及74份空 Owner 证明。[旧七组运行](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51302350750) 的四组失败保持原状态；其他 mean 失败仍需各自完整诊断，不能推定与标量查询同因。

## self-seed Storage 修复

[原 OwnedLeaf 运行](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51314948843) 的54次主比较通过，压力比较失败。已完整保存的案例7与13表明，旧 native 保留 leaf/seed/gradient 的 Storage 别名，而固定 Torch 首次 gradient Storage 独立。

HIA 修复只改 `f64permute_seed_v1` 三处源码：tracked leaf 尚无 gradient binding，且 seed handle 等于经验证的 view base handle 时，调用原 `f64ad_seed(seed, seed)` 获得独立 Storage。同单元其他101个函数及其他63单元保持。原失败镜像为4010 core/4038 definitions；当前候选为4019/4047，保留原 e13 Owner，未合入 c7 Owner。

[作用域 SOURCE](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51348633346) 已实际通过109项完整输入、13个 Python 源、64个单元、16条完整源码路线、10项拒绝控制及4项支持单元控制。此前汇总和跨模块同名检查失败的记录仍保留。

新 [native 运行 51360746812](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51360746812) 的当前 checkout、作用域 SOURCE、绑定、不可变准入及原 OwnedLeaf SOURCE 均退出0；第15步因 `.native-active` 未检出原 `tests/main3908_unified_mse_reporting_v1/controls.py`，在 HIA 编译前失败。[完整失败记录](../continuation/actual_collector_terminal_recovery_v1/self-seed-native-qualification/81af736cc1057f299932e379b5eca0bc6eef9fb1/root-precompile-failure-finding.json) 保存23个完整输出、5个身份索引及原始缺失文件错误。

原工作流、参考脚本及原 SOURCE 的间接依赖已在99cfcc7补齐：[根端完整复核](../continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/checkout-closure-fix-v1/root-review.json) 与[独立复核](../continuation/f64_permute_gradient_layout_v1/independent-review-v1/self-seed-native-checkout-closure-source-review.json) 保留原828项输入的顺序，补入291项未修改源码。两个实际 checkout 均固定1121条路径；55个完整步骤、21段 heredoc、2段 inline Python 和2349字节原 PAX 程序保持。原54次主比较、压力集32次交叉比较、16次 native 冷一致性和16次参考冷一致性保持。[新运行51373223774](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51373223774) 已越过原缺失 reporting controls 的步骤，之后第20步 bootstrap 构建失败：原 rankn 工具链要求的 `.native-active/tools/modules` 未被检出。[完整终态与失败诊断](../continuation/actual_collector_terminal_recovery_v1/self-seed-checkout-closure-native/99cfcc7dde5c108b323932256b4f67b968dff082/root-bootstrap-failure-finding.json) 已保存3,381,159字节完整日志、23个完整源码输出和5个身份索引。正在按原工具链的实际文件读取与目录遍历继续补齐编译依赖；该候选的原生比较尚未执行。

## AdamW 状态初始化顺序

原 [30例运行](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51332494702) 的两次 native 子进程均在600秒内完成，原比较停在第27例 `typed-mixed-ordered-failure`。一次受限恢复会话已从原 artifact 完整恢复并核对99个选定成员，使用16次 HTTP 请求、17,257,654字节确认传输，没有重新执行原生计算或重置旧预算。

[完整恢复及诊断](../continuation/actual_collector_terminal_recovery_v1/optimizer-phase30-original99/1dbdf7e7998c7862d0a5c0b9c936d4b97812fdd4/root-original99-recovery-finding.json) 已保存90个原案例、3个完整观察凭据和7个辅助输出；6个大型原始比较输出在 root 仍只有身份索引。两次 native 的状态键为 `[0]`，固定 Torch 为 `[0, 1]`：Torch 在读取第二组缺失的 `lr` 前已创建 `step`、`exp_avg`、`exp_avg_sq` 零状态，原接口先读取所有选项。

已发布 [候选代码](../continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/candidate-owned.py)，在对应位置调用原 native 零分配、视图及60202状态导入接口；保留已发布状态，清理未发布临时值。该优化器实际候选仍属原4005 core/4033 definitions 镜像，未把其他镜像的结果转移过来。

[实际 SOURCE 运行 51365758275](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51365758275) 已通过20项顺序、分配、导入、视图、清理及文件控制，及原2项输出控制；24项执行输入、15个 Python 源和2段完整工作流程序已验证。[6个完整输出](../continuation/actual_collector_terminal_recovery_v1/optimizer-adam-lazy-state-source/c40d1e04bb036a57533f7d1529136d26054f80e1/root-actual-source-finding.json) 已保存。SOURCE 使用明确的 recording seams。下一步接入实际 native 调用，重跑原30例、90次比较及600秒期限。

新的原生接入代码及 [SOURCE 工作流](../.github/workflows/hia-optimizer-lazy-adam-native-source.yml) 已随当前交付发布：[完整接入复核](../continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/root-source-release.json) 保留原93项输入，当前数值输入117项，SOURCE固定输入120项、69个 Python 源、2段内嵌程序和121条检出路径。原26文件安装增加第五个明确替换成员 `_optimizer/owned.py`；原9848字节采集比较段保持，增加17项绑定控制并要求同作业内重跑原20项状态控制。独立复核发现的 standalone gate 未传 observation 回调已精确修正；原30例、90比较及600秒限制保持，原生数值结果仍待新运行。

## 公共 isfinite

公共方法与函数调用、原生 opcode122、当前 Runtime 准入均已实现并完成 SOURCE 检查。准入 SOURCE 通过45项方法检查、5项原导入控制、2项完整包导入、12项拒绝控制及7个明确父来源绑定。

[有限 collector SOURCE](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51362620595) 已通过17项实际控制、588项固定输入及238个 Python 源。[完整512,482字节报告及派生门](../continuation/actual_collector_terminal_recovery_v1/isfinite-finite-source/0babd876f74b29da7a2fbf9dfe359d1ed1779f11/root-actual-source-finding.json) 已保留。同作业1,616,056字节 canonical 准入报告在 CI 完整读回，root 只收到该大报告的身份索引。

经完整工作流和实际依赖复核，native 包已由 [060f556](https://github.com/TrillionniumFoundation/HeptaTorch/commit/060f55636e40ac61c5c6591939e4f1275f860deb) 发布，[运行 51365049934](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51365049934) 正在执行。原79种输入配方与两种公开调用形式形成每子进程158例；验收要求316次 native/参考比较、158次冷一致性、318次空 Owner 观察及1582次查询重放。原600秒子进程和3600/30/60秒外层限制保持。该候选包含 c7 Owner，未合入独立 self-seed 修复。

## 五个公开谓词入口

`isnan`、`isinf`、`isposinf`、`isneginf` 和 `signbit` 的 Tensor 方法与函数入口已在 [cdac7a4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cdac7a495c377ad343c5cfa1fc3d5bf8c746f950) 发布。它们通过现有 HIA 路由120、121、123、124、126返回独立 Bool Storage、零 Version 和原输入形状，保留主异常与清理行为；现有 `isfinite` 和原202个定义区域保持。

[实际 SOURCE 运行51376129749](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51376129749) 已通过150项控制（原45项 isfinite、45项新事务、52项其他入口类型/签名、8项封闭路由拒绝）、2次完整26文件包导入、2项文件控制及2项原输出控制；66项固定输入与36个 Python 源全部完整检查。[全部5个完整输出及实际诊断](../continuation/actual_collector_terminal_recovery_v1/predicate-public-extension-source/cdac7a495c377ad343c5cfa1fc3d5bf8c746f950/root-actual-source-finding.json) 已保存，没有未接收的索引替代完整输出。该测试使用明确的 SOURCE transport fixtures，没有实例化实际 Runtime/Owner，也未进行数值数学；原生准入与真实比较继续推进。

当前扩展范围为既有 CPU Bool/I64/F32/F64/F16/BF16、rank0–4及原容量上限，未增加 out、complex、sparse 或非CPU重载。完整类型与全部 PyTorch 重载仍由完整验收账本约束。

## 其他已经通过的有限原生结果

| 范围 | 实际结果 | 完整记录与边界 |
| --- | --- | --- |
| 当前 integer-axis / sum / mean 161 | [运行 51316917400](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51316917400) 的原 collector 与最终原始验收步骤成功；验收代码要求 161 案例在两冷 native 上共 322 次比较、18 controls、22 空 Owner 证明 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/current-integer161-native/5a1246c76ad92c2d49feb3d9b989879fb5e3084c/root-actual-native-findings.json)。原数值谓词在 CI 完整执行；root 收到 32 个完整输出，较大的 collection 与最终 join 只收到完整身份索引，没有在 root 再计算这些大报告。该结果不转移到新的 Owner 镜像。 |
| Private 分配容量及原 finite gate | [运行 51330807663](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51330807663) 在同一新作业内完成两冷原生采集和原 gate 纯读回；四组 confirming triples、12 个 confirming private processes 通过 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/private-allocation-module-receipt/1cda80f5191f5b4359c631fb99a2b212b037157e/root-actual-finite-findings.json)。59 个完整输出已保存。失败后的 699,024 字节 Owner 回滚、成功的 1,223,312 字节 Owner 和原始输入/EOF/清理检查在 CI 保持完整；大 join 与部分 raw 文件在 root 只有身份索引。 |

## 接下来的执行出口

1. 补齐 self-seed 原 bootstrap 的模块目录与完整编译依赖，重跑原完整 native 比较。
2. 跟进已激活的 Owner 七组原 collector，保留全部比较、失败诊断和停止后读回。
3. 执行新的 AdamW 原生绑定 SOURCE，再按原30例及90次比较执行修复候选。
4. 跟进当前 isfinite native 运行，按实际结果修复数值或生命周期问题。
5. 在已通过五谓词 SOURCE 的基础上，完成候选准入与真实原生数值测试。
6. 将通过的明确实现继续整合到统一运行时，推进完整声明、导数与17个子系统合同。完整账本当前保持 HOLD。
