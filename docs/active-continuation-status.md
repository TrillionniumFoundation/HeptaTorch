# HeptaTorch HIA 重写：当前已核验推进状态

本页根据 `fbd0484d3e34f295ee254c87cec4964917cb9bf4` 及保存的实际记录更新。分支为 `hia/continuation-20261215`；完整证据入口为 [v21状态](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v21/root-continuation-status.json) 和 [恢复清单](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v21/recovery-delta.json)。

## 当前执行

| 工作项 | 已核验结果 | 剩余出口 |
| --- | --- | --- |
| 七组F64 native总装 | 在a5641b6发布。根实际重跑2491项独立静态检查，七份实际SOURCE报告168个谓词通过；保留965旧输入并加14项、19个完整内嵌Python及原七组launcher。 | [作业51447423157](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51447423157)的transport_source已成功，native运行中。仍须实际达到1320比较、180控制、74空Owner、14 native children、7 reference children与2次cold build。 |
| native布局SOURCE120 | [51437579148](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51437579148)成功，29份完整输出1,332,459B，144项根核对和148项独立核对通过。 | 20份大输出仍为INDEX。新native作业内仍重跑完整SOURCE前置门。 |
| 停止后诊断SOURCE121 | [51438609834](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51438609834)成功，16份完整输出301,744B，0 INDEX；28真实文件控制、2 emitter及115项根核对通过。独立decoder13控制由根重跑。 | 已绑定新native总装；不转移为数值资格。 |
| logical／tracked JSON报告修复 | 在3223a65发布；[SOURCE123](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51446512745)成功，7新增边界控制通过。原12个custody区域和严格writer完整保留，原122失败保留。 | 完整小报告与组合门记录322方法、18组合、684个tuple字段转换、679输入和270 Python。根已读7完整输出；2,598,387B main和1,563,713B tracked仍为INDEX。native constructor/admission保持HELD。 |
| 固定原始源码36／36 | 原缺失3文件18,077B已真实取得、完整hash和固定commit一致；36份共1,234,365B。binder实际读39固定输入1,800,452B，生成11文件。UTC修复15控制通过，原11完整结果保留。 | 实际SOURCE工作流在fbd0484发布；[51449552333](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51449552333)正在运行。需原35+13和新8控制、真实物化88文件／44配对／2,627,098B及原3个verify通过。 |
| 完整报告与共用HIA链 | logical／tracked新artifact固定为24,123,176B，尚未下载；旧115与Owner archive预算仍关闭。 | reader将只读取两个固定member，完整校验并保存不可变UTF-8 parts。共用HIA build/probe/portable/pipeline与新鲜同作业SOURCE协调器继续实现，native仍待独立验收。 |

七组native保持600秒child、3600秒外层、30秒清理和60秒封存。十份完整同作业SOURCE报告必须先于HIA阶段通过；28个stderr／runner优先输出、2MiB渲染预算、完整原始输出及PAX/fallback保留。详见 [native根审阅](../continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-activation-v1/root-native-publication-review.json) 和 [SOURCE123根门](../continuation/actual_collector_terminal_recovery_v1/logical-tracked-report-json-repair-source/3223a65c25a477a7e7369b398bdb614fba6d974b/actual-source-gate.json)。

## 接下来的闭环

1. 完成当前七组native运行和完整读回，按原比较与Owner条件处理真实结果。
2. 完成36／36实际SOURCE门后，独立审阅retained-Git来源接入，保留真实取得记录、原verify、原35+13与新8控制。
3. 取得logical／tracked两份完整大报告，联结新7控制、原322方法、18组合及tracked结果。
4. 完成共用HIA构建、固定image与新鲜SOURCE协调器，再执行独立native/Torch比较。

[完整验收账本](../compatibility/full-acceptance.json)仍为 **HOLD：0／2590完整native声明、0／688完整derivative声明、0／17完整子系统**；17项中10项IN_PROGRESS、7项OPEN。有限域的原生成果保留其原始范围。完整前端dispatch、序列化、加速器、分布式、compiler/export、数据流水线及最终集成等契约仍需完成；全量PyTorch替换尚未完成。

## 历史阶段记录

以下保留截至 `7c2b65c76ddc2be18a8c7694037cc46958fd8afe` 的阶段快照。其中的“本次”和“下一步”属于当时的执行记录，当前状态以上文为准。

### 已验证结果和当前阻塞

| 工作项 | 本次实际结果 | 下一步 |
| --- | --- | --- |
| Adam / AdamW 延迟状态初始化 | [原生作业51386138033](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51386138033)成功。固定实际后置验证报告90次原始30用例比较、12次完整原始视图还原、2个原生进程、1个固定 Torch 进程、8个原始 Owner。独立审查逐项核对三份完整 case27 的10个 Tensor 观察、参数组顺序、数值位模式、形状、dtype、Version 和异常；状态键均为[0,1]。 | 此有限问题已获得实际原生结果。完整 Optimizer 和全量 PyTorch 资格保持未完成；990MB总报告和大体积 child/readback 在本次根审查中仍为 INDEX。 |
| F64 metadata Owner | HIA修复 `ec9b4ee` 的实际 SOURCE103 已通过。公共构建接入 `d69afd4` 的[实际 SOURCE106](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51401899490)再次通过：491输入、168 Python、3嵌入程序、7 helper imports、76+106分类、10 portable、10 pin、2输入拒绝、3家族绑定拒绝、2 emitter。完整488,113B主报告及659,923B新鲜Owner报告已保留。 | 公共 canonical SOURCE已在7c2b65c发布且实际作业51410435063通过：619输入、242 Python、18 imports、44类检查、15拒绝、5变更、75行为、14终端与2输出控制。七组原始collector的后续接入仍在推进。 |
| Owner 错误输出 | `4525d12` 的实际 SOURCE102 通过6新+2继承控制，28个受控错误 fixture 在原2MiB预算内完整输出。 | 新原生作业必须采用这个已审查 emitter；它不等于已恢复旧七组失败的28个原始 stderr/runner 正文。 |
| 公共 any/all | `cc286dd` 新增 Tensor 与真实 functional 入口，复用HIA118/119。[实际 SOURCE108](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51403725316)通过全部322项：150旧谓词、86 any、86 all；真实26/27文件包导入、2文件控制、2 emitter、102完整输入及53 Python。完整772,752B报告已取回。 | 当前仍为SOURCE候选，保留父_load身份。需要独立canonical/profile/image接入和实际native/Torch验证。c7浮点预查询的whole-call Owner问题仍为HOLD。 |
| 其余浮点 metadata Owner | 新分支候选基于843 F64修复，针对F32=0、F16=5、BF16=6补充metadata13/96；保留完整帧相等及no-grad/history0条件。 | 独立包153ad16的实际作业51409878436通过：127输入、19 Python、3嵌入程序、原76+106及当前193全部通过；42 preserve/151 fallback、12 portable、10 plan、2 emitter。完整1,027,595B报告已收到；未增加tracked查询资格。 |
| 五个有限谓词 | `62dd202` 已启用原始独立collector和600秒child的native验证。[作业51396634409](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51396634409)在第52步上游源码请求返回HTTP429后停止。当前作业内五套18控制SOURCE通过，两次构建机器码一致；59完整输出与11索引已保留。 | 数值collector未开始。与self-seed一并核对固定上游源码复用方案；不转移isfinite的旧有限通过。 |
| self-seed 数据闭包 | `4ee3ff9` 的[作业51397176297](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51397176297)已通过旧缺失cases.json的位置，并再次完成两份相同的4019函数/64单元构建，机器码SHA256为8d414721c1aa8a2753f52f174d299856bce761ae4b2e2a824c0c934d02f70af1，大小14,970,880B。 | 后续第46步固定上游源码请求返回HTTP429，监督器严格停止。54/32数值套件未执行；完整transport记录已恢复并逐条核对；下一次请求因Retry-After300秒大于剩余178秒而未发生。固定源码复用已取得28/36完整不同正文，新连接器读取在另一项429处停止，缺8项正文，复用流程仍未准入。 |
| 旧Owner7归档元数据 | [受限作业51398590026](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51398590026)的SOURCE30+12通过，实际读取仍失败：必需manifest为24,297,069B，超过原16MiB单文件上限，打开前即拒绝。七个其他小成员共1,072,647B完整恢复。 | 本次单会话结束。两次范围请求实际1,618,194B、预留1,618,196B；大tar为ZIP method8且正文未打开，旧28个内层错误正文仍未恢复。 |
| 既有isfinite有限结果 | 作业51365049934已通过316参考比较、158冷进程比较、318空Owner检查、1,582检查点。 | 限于当时固定镜像及范围，不等于全契约资格，也不转移给新any/all或其他谓词。 |

### 已核对的优化器修复边界

两次原生child耗时572.673794518秒和577.269910195秒，固定Torch为17.185075248秒；均在原600秒预算内退出0、stdout/stderr EOF、没有强制清理或残留子进程。外层3600/30/60秒限制未变。

case27中，先前F64参数完成更新并从Version0变为2；后续F32参数保持Version0，但其step、exp_avg、exp_avg_sq已初始化为与Torch完全相同的零状态，然后保留KeyError('lr')。两份原生记录仍明确记载已完成group0。历史失败原生记录只有状态[0]，继续保留为失败。

根和独立审查取得37个完整输出，包含三份完整case27和两份126记录的phase JSONL。90次比较是固定实际CI后置验证的结果；本次没有在根重新读回990MB总报告、全部大体积child/readback或重放所有Owner/CAS历史。

### 证据和验收边界

终端单次读取停止表现含 **111** 个实际作业，已捕获的日志不重复请求。已保存104–109，新增110–111的原始终端、完整可取得输出、失败和INDEX边界随本次证据保存。源码报告保留原始字节；大整数物理时间戳未通过JSON重新序列化覆盖。any/all报告的before/after物理事实还进行了完整原始JSON区域相等检查。

全项目验收仍为 **HOLD：0/2590 native完整契约、0/688 derivative完整契约、0/17系统完整契约**；注册的全契约VERIFIERS仍为空。有限用例通过和SOURCE通过不关闭完整契约。未宣称全量重写完成，也未宣称连续40小时目标已经达成。

### 完整结果文件

- [优化器实际审查](../continuation/actual_collector_terminal_recovery_v1/optimizer-lazy-adam-native/ad4c349c964d95ee7b9b52c6018f0b3a6be767cd/independent-review-v1/retained-case27-and-finite-scope-findings.json)
- [Owner公共构建SOURCE](../continuation/actual_collector_terminal_recovery_v1/owner-f64-common-source/d69afd48e5ee0c108f196cf30204d4bc995ea8eb/root-source-finding.json)
- [any/all实际SOURCE](../continuation/actual_collector_terminal_recovery_v1/public-any-all-source/cc286ddb02d3dc9c388c9f22689273f7c623cc01/root-source-finding.json)
- [self-seed实际停止位置](../continuation/actual_collector_terminal_recovery_v1/selfseed-data-closure-native/4ee3ff9efdd21ef9405cdf9577a64e6d831b9bda/root-attempt-finding.json)
- [旧归档受限读取](../continuation/actual_collector_terminal_recovery_v1/owner-seven-pax-metadata/7945b22caa3b42db936026bb04536bae6e23f0b5/independent-actual-metadata-findings.json)

较早进展及失败原文保存在对应固定提交和各自完整证据目录；本页仅列当前状态。

- [五谓词实际停止位置](../continuation/actual_collector_terminal_recovery_v1/predicate-public-extension-native/62dd202158849cfe0ee628954b05b7d7628d319d/root-attempt-finding.json)

### 本次新增实际 SOURCE 结果

- [完整浮点 metadata SOURCE 验收](../continuation/actual_collector_terminal_recovery_v1/floating-metadata-owner-source/153ad167b274644f0a5bf974c40b5851b3961b77/root-source-finding.json)：原始6个完整输出，0 INDEX、0缺失；原始大整数物理事实保留在未改写的报告中。
- [F64公共接口 SOURCE 验收](../continuation/actual_collector_terminal_recovery_v1/owner-f64-canonical-source/7c2b65c76ddc2be18a8c7694037cc46958fd8afe/root-source-finding.json)：原始7个完整输出，0 INDEX、0缺失；完整619输入均与固定fixture吻合。
- [self-seed传输重建](../continuation/actual_collector_terminal_recovery_v1/selfseed-data-closure-native/4ee3ff9efdd21ef9405cdf9577a64e6d831b9bda/transport-review-v1/root-retained-transport-review.json)与[五谓词传输重建](../continuation/actual_collector_terminal_recovery_v1/predicate-public-extension-native/62dd202158849cfe0ee628954b05b7d7628d319d/transport-review-v1/root-retained-transport-review.json)分别保留174/128完整记录，155/102次HTTP尝试，原失败没有改成数值通过。

### 继续接入的实现

七组原始测试的core与adapter绑定已封存待根审查，保持原71/70 core病例、全部公共套件、600秒child与原外层退出条件。公共any/all的新有限收集器保持原147/192/264配方及新增parser病例；其完整canonical/profile和原生接入仍未启用。带梯度metadata查询正在独立开发：必须先完成原trial；任何真实Owner字节变化继续走原提交行为。
