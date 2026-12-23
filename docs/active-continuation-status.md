# HeptaTorch HIA rewrite — current verified continuation

Current code head before this evidence commit: `4ee3ff9efdd21ef9405cdf9577a64e6d831b9bda`.

## Current outcomes

| Workstream | Verified result | Pending execution or work |
| --- | --- | --- |
| Owner F64 metadata preservation | HIA support-unit fix published as `ec9b4ee`. Actual SOURCE run `51396069727` passed: 76 predecessor + 106 successor classifier cases (15 preserve, 91 fallback), 10 portable refusals, 10 pin-boundary checks and 2 emitter controls. Whole 659,808-byte report received. It verified 115 inputs, 16 physical + 3 embedded Python programs and the complete 64-unit source graph; 63 units stay unchanged. | New canonical/build/profile bindings are being prepared. Actual HIA compilation and native rerun of this successor are still required. |
| Owner error visibility | Published as `4525d12`. Actual SOURCE run `51394750253` passed 6 new + 2 inherited controls, with 28 controlled fixture bodies reconstructed under the original 2 MiB budget. Whole 59,739-byte report retained without reserialization. | This does not recover the 28 original native stderr/runner bodies. Bounded original PAX metadata recovery is separately under root review. |
| Five finite predicates | Corrected admission SOURCE and all five 18-control SOURCE suites passed at `9220869`. Native workflow activated at `62dd202` after root and independent reviews, with five original independent outer collectors and unchanged 600-second children. | Native run `51396634409` is in progress. No new numerical pass is claimed. |
| Self-seed data closure | Published as `4ee3ff9`: seven unchanged original observer/data files added to the sparse checkout; original 1,211 rows retained, final 1,218 fixed files / 447 Python files / 1,220 paths per current checkout. Root independently joined 157 declared role occurrences over 124 paths and the Main435/pressure448 registries. | Native run `51397176297` was queued at the last read. Prior run `51385178416` successfully built twice but failed on missing cases.json; that failure remains recorded. |
| Optimizer lazy Adam | Native successor remains at `ad4c349`. Run `51386138033` has reached the original optimizer30 experiment with two native children and one fixed Torch child. | Result pending under original 600-second child limits. No terminal log GET yet. |
| Prior isfinite finite native | Actual `51365049934` passed 316 reference comparisons, 158 cold comparisons, 318 empty-Owner checks and 1,582 checkpoints. | This finite result is not transferred to the five new predicates or whole PyTorch. |

## Evidence and scope

The terminal capture stop list now contains **103** actual jobs. Captured jobs use one terminal log GET and are never fetched again. Runs102–103 retain all complete original SOURCE bodies, with no INDEX-only or missing output. No archive GET has been made for the failed Owner7 artifact. Original Owner7 run `51370418068` remains failed: all seven outer collectors exited1, and eight retained native-b F64 refusal rows show allocation relocation despite equal recorded Owner contents. Missing child outcomes are not inferred from elapsed time.

The project-wide acceptance ledger remains **HOLD**: **0/2590 native operation contracts, 0/688 derivative contracts and 0/17 system contracts**. The registered full-contract verifier set remains empty. Full PyTorch replacement and 40 hours of continuous execution are not claimed.

## Previous recorded status (historical)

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

本次发布补齐原 bootstrap、sessions、runtime 三阶段实际读取的六个工具链包。保留1119项原输入及顺序，补入92项未修改文件；6个 Git 目录的全部93个成员、90条初始及60条嵌套校验关系已完成根端与独立复核。两次当前检出各1213项路径、1211项固定输入、441个 Python 和3个 Bash 文件完整对应；原59步中的56步及全部23段 Python 程序保持原字节，编译器、HIA、数值检查与所有时限保持。见[修复根端复核](../continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1/bootstrap-checkout-closure-v1/root-review.json)。新的实际原生作业仍须通过，原失败记录保留。

## AdamW 状态初始化顺序

原30案例运行暴露了 AdamW 对第二参数组读取缺失学习率前已创建状态的顺序差异。当前候选通过原生零值、cast、view 与导入60202建立 step、exp_avg、exp_avg_sq，然后进入原参数组逻辑；只清理尚未发布的包装对象，保留已发布状态和主异常。原30例、90次比较、600秒子进程及3600/30/60秒外层限制保持。

[实际状态顺序 SOURCE 运行51365758275](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51365758275) 已通过20项控制。新的[实际 native 绑定 SOURCE 运行51378737587](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51378737587) 也通过：35项递归、32项边界、18项阶段、17项观察、17项当前绑定、20项状态顺序检查及原 smoke。完整[实际 gate 与诊断](../continuation/actual_collector_terminal_recovery_v1/optimizer-lazy-adam-native-binding-source/635116e28810c9b2eb228b00775d1c38b48cecc3/root-actual-source-finding.json) 已在0097731发布，root保存11个完整输出；两个较大输出为身份索引，由 CI 完整读取。

原生 HELD/ACTIVE 工作流的归档请求曾重复加入449项已请求路径。修正版保留原完整请求前缀，追加项仅在缺席时加入，完整集合为574/585项；严格唯一性、目录重叠检查及 PAX 读回保持。修正版已完成独立源码复核，根端正在完成发布复核。当前 SOURCE 通过不代替原30例的实际原生90次比较。

## 公共 isfinite

[完整原生运行51365049934](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51365049934) 已成功，实际完整 gate 为 `PASS_COMPLETE_FINITE_ISFINITE316_158COLD_318EMPTY_1582CHECKPOINTS`。79组原配方分别经 Tensor 方法和函数入口形成每个子进程158例；两次独立 native 与一次原 Torch 参考完成316次数值比较、158次冷一致性比较、318次空 Owner 检查及1582次检查点重放。原600秒子进程和3600/30/60秒外层限制均保持，所有退出码为0。

[完整 gate、实际原生诊断及接收范围](../continuation/actual_collector_terminal_recovery_v1/isfinite-finite-native/060f55636e40ac61c5c6591939e4f1275f860deb/root-actual-finite-native-finding.json) 已发布。root接收到47个完整输出及14个索引；11,579,041字节的完整联合报告、原始大观察与比较由 CI 完整读回，root未收到这些大报告的完整内容，未重新计算其中的全部数值。

该通过结果绑定060f556候选、其有限 CPU dtype/rank/容量范围与 c7 Owner，未合入独立 self-seed 修复，也不转移给五个新谓词或完整 PyTorch 账本。

## 五个公开谓词入口

`isnan`、`isinf`、`isposinf`、`isneginf` 和 `signbit` 的 Tensor 方法与函数入口已在 [cdac7a4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cdac7a495c377ad343c5cfa1fc3d5bf8c746f950) 发布。它们通过现有 HIA 路由120、121、123、124、126返回独立 Bool Storage、零 Version 和原输入形状，保留主异常与清理行为；现有 `isfinite` 和原202个定义区域保持。

[实际 SOURCE 运行51376129749](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51376129749) 已通过150项控制（原45项 isfinite、45项新事务、52项其他入口类型/签名、8项封闭路由拒绝）、2次完整26文件包导入、2项文件控制及2项原输出控制；66项固定输入与36个 Python 源全部完整检查。[全部5个完整输出及实际诊断](../continuation/actual_collector_terminal_recovery_v1/predicate-public-extension-source/cdac7a495c377ad343c5cfa1fc3d5bf8c746f950/root-actual-source-finding.json) 已保存，没有未接收的索引替代完整输出。该测试使用明确的 SOURCE transport fixtures，没有实例化实际 Runtime/Owner，也未进行数值数学；原生准入与真实比较继续推进。

当前扩展范围为既有 CPU Bool/I64/F32/F64/F16/BF16、rank0–4及原容量上限，未增加 out、complex、sparse 或非CPU重载。完整类型与全部 PyTorch 重载仍由完整验收账本约束。

完整准入源码已在[0097731](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0097731d0a52f39b7dbb9db73df0efafb563c4bc)发布，保留原10445字节 native 准入函数、完整父验证器与全部原输入。[实际准入 SOURCE 运行51384348647](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51384348647) 在负向测试定位新方法文本时失败：`runtime_raw.count(original_new) == 1` 不成立。root保存完整1112字节 stderr、退出码1与[原失败记录](../continuation/actual_collector_terminal_recovery_v1/predicate-public-extension-admission-source/0097731d0a52f39b7dbb9db73df0efafb563c4bc/root-actual-source-finding.json)。源测试目标正在按真实定义修复，13项拒绝检查、7项精确父身份检查和完整原生准入函数保留；后续五谓词数值流程须绑定修正版。

## 其他已经通过的有限原生结果

| 范围 | 实际结果 | 完整记录与边界 |
| --- | --- | --- |
| 当前 integer-axis / sum / mean 161 | [运行 51316917400](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51316917400) 的原 collector 与最终原始验收步骤成功；验收代码要求 161 案例在两冷 native 上共 322 次比较、18 controls、22 空 Owner 证明 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/current-integer161-native/5a1246c76ad92c2d49feb3d9b989879fb5e3084c/root-actual-native-findings.json)。原数值谓词在 CI 完整执行；root 收到 32 个完整输出，较大的 collection 与最终 join 只收到完整身份索引，没有在 root 再计算这些大报告。该结果不转移到新的 Owner 镜像。 |
| Private 分配容量及原 finite gate | [运行 51330807663](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51330807663) 在同一新作业内完成两冷原生采集和原 gate 纯读回；四组 confirming triples、12 个 confirming private processes 通过 | [实际结果](../continuation/actual_collector_terminal_recovery_v1/private-allocation-module-receipt/1cda80f5191f5b4359c631fb99a2b212b037157e/root-actual-finite-findings.json)。59 个完整输出已保存。失败后的 699,024 字节 Owner 回滚、成功的 1,223,312 字节 Owner 和原始输入/EOF/清理检查在 CI 保持完整；大 join 与部分 raw 文件在 root 只有身份索引。 |

## 接下来的执行出口

1. 跟进已发布的 self-seed bootstrap 完整依赖修复，推进原54次 permute 与32次 pressure 比较。
2. 跟进 Owner 七组原 collector，保留全部比较、失败诊断和停止后读回。
3. 发布完成复核的 AdamW 原生候选，按原30例及90次比较验证修复。
4. 修正五谓词准入的实际负向测试目标，重跑原完整 SOURCE 并同步后续全部绑定。
5. 接入五个谓词各79配方、双入口、两冷 native 与一次 Torch 参考的实际数值测试。
6. 将通过的明确实现继续整合到统一运行时，推进完整声明、导数与17个子系统合同。完整账本当前保持 HOLD。

