# HIA 全量重写：当前推进状态

已核验代码基线：[4f78938f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/4f78938f631f0a3d56c2f4ca72446df21c515ade)。开发分支为 `hia/continuation-20261215`。

## 完整验收

固定目标为 **2,590 个 native 声明、688 个导数声明、17 个完整子系统合同**。[完整账本](../compatibility/full-acceptance.json) 仍为 `HOLD`，`whole_pytorch_rewrite_complete=false`；[完整验证器注册表](../tools/acceptance_contracts.py) 仍为空，完整合同验收为 **0/2,590、0/688、0/17**。有限 CPU 测试通过不直接增加完整合同注册数。

## 已发布的 4019 HIA 候选

[完整源码及父版本还原](../continuation/f64_mean_avx2_order_union_v1/READY-source.json) 合并 typed permutation、F64 mean AD 和 AVX2 归约次序修复：**4,019 core 函数、4,047 native definitions、64 单元、45,456 调用、31,867 跨单元调用**。完整逻辑源为 13,396,449 字节，SHA256 为 `14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897`。本次变更在第 57、58 单元，其余 62 单元保持；原 32,768 跨单元调用上限保持。

[统一加载和门绑定](../continuation/f64_mean_avx2_order_union_v1/bindings-v1/root-integration-review.json) 已发布。共同构建 fixture 为 `cb5c886f`，公共 SOURCE fixture 为 `c605346b`。新 [HIA SOURCE](../.github/workflows/hia-f64-mean-avx2-order-union-source.yml) 和 [公共包 SOURCE](../.github/workflows/hia-f64-mean-avx2-order-public-source.yml) 运行 `51246074411`、`51246074371` 已实际通过，完整报告已恢复并核对。前者读取 361 文件、编译 136 个 Python 源、通过真实 gate 正负输入控制及 13 项源码拒绝控制；后者编译 149 个 Python 源、通过原 5 项包控制、22 项接口 class-source 检查和 4 项负控制。新的两冷构建和数值结果仍待实际执行。

完整证据：[4019 SOURCE](../continuation/actual_collector_terminal_recovery_v1/4019-union-source/1e176f76cc77de9aa421c38b529d785a3f591ae9/root-actual-source-pass.json)、[公共包 SOURCE](../continuation/actual_collector_terminal_recovery_v1/4019-public-source/1e176f76cc77de9aa421c38b529d785a3f591ae9/root-actual-source-pass.json)。新 collector 保存控制对应独立运行 `51251547514`、`51251547767` 也已实际成功：[共同管线完整结果](../continuation/actual_collector_terminal_recovery_v1/4019-common-collector-source/2ba352c4de0a08c24e20c6e5303b2cf6b9693bd6/root-actual-collector-source-pass.json) 通过 9 个 SOURCE 组、7 个 Python 编译和 6 个实际模块导入；[公共管线完整结果](../continuation/actual_collector_terminal_recovery_v1/4019-public-collector-source/2ba352c4de0a08c24e20c6e5303b2cf6b9693bd6/root-actual-collector-source-pass.json) 实际编译 155 个 Python 文件，执行两个 SOURCE collector 与两个监督器 smoke，保留两组各 32 项原 boundary、13 项原 Prepared mean 和 5 项导入控制。两条管线分别通过 32 项实际文件 I/O 和序列化控制；两份完整原始报告已逐分片及整体核对。

共同原测试计划为 282 次比较、58 项 controls、34 份空 Owner 证明；公共 mean 两种调用与 11 接口计划为 452 次比较、100 项 controls、10 份空 Owner 证明。这些是计划覆盖，并非已通过计数。

两条原生工作流已提交：[共同 HIA 构建及 mean / typed](../.github/workflows/hia-f64-mean-avx2-order-union-native-qualification.yml)、[公共 mean 与 11 接口](../.github/workflows/hia-f64-mean-avx2-order-public-native-qualification.yml)。[完整整合审查](../continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/root-native-workflows-integration-review.json) 分别核对 404 与 397 个固定输入、12 与 10 项完整源码正反还原、42 与 43 个完整原步骤；公共工作流保留原 16 项 HTTP 传输检查。两个流程在同次作业内重新执行 SOURCE 后才构建 HIA，完整 collector 采用 3,600 秒执行、30 秒清理、60 秒封存和 75 分钟 step 上限。新的真实两冷构建、数值出口和最终 join 仍须以实际作业结果判定。

## 单一 4019 Runtime 上的归约接口整合

[完整整合审查](../continuation/public_tensor_4019_reductions_union_v1/frontend-v1/root-source-integration-review.json) 已把原 F32 mean100 与 argmin/argmax164 接入公共 4019 Runtime：原 arg 方法完整插入，原 64 个 HIA 单元及七个 opcode60017 provider 单元保持，加载器只接受同一完整 4019 准入，不回退旧镜像。原 F32 的 100 个配对案例和全部比较函数保持；其七个旧控制中四个生命周期控制继续执行，三个“F64/tuple/list 尚不支持”拒绝项按已扩展接口显式迁移，未转移旧 suite 的成功结论。

这次源码整合逐一核对 418 个物理文件及当前树绑定，包含 415 个 fixture 输入、169 个 Python 源。SOURCE 工作流保留五项原包导入控制，增加完整接口与拒绝检查；完整证据输出按 2MiB 实际渲染预算保存，超预算文件仅输出完整身份索引且保留原文件，并有两项真实文件控制。实际 CPython、原生构建及数值结果仍待执行。标量 Tensor index 与后续 bool 维度修复将分别经过实际门禁后并入同一 Runtime。

共同原生运行 `51257196053` 的[完整失败定位](../continuation/actual_collector_terminal_recovery_v1/4019-common-native-failure/314543a07ea7d79b128a91480da515e9c66636bc/root-original-core-export-failure.json) 已读回：候选 build 在原 `portable.check_sources` 拒绝核心单元未导出全部定义，尚未进入这次候选编译。root 整读第 57 单元，确认 53 个本地函数仅导出 47 个，缺少六个 `f64mean_avx2_*` helper；接下来补齐导出并调用完整原检查器执行新的 SOURCE 门禁，保留所有函数体和原严格检查。Main54 / Version16 运行 `51246376102` 的[完整终态及固定产物元数据](../continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/root-original-comparison-failure-status.json) 已封存：步骤 48 的原 54 比较、49/50 的两侧观察报告成功，51 压力比较失败；其完整比较报告与 stderr 需要从固定原产物独立读取，当前不推断具体数值原因或新资格通过。公共原生运行 `51257196012` 仍在执行。

## 新增标量整数 Tensor 接口

[完整标量接口及 SOURCE 整合审查](../continuation/public_tensor_arg_reduce_scalar_index_v1/source-qualification-v1/root-source-integration-review.json) 已实现 `Tensor.__index__`，并让 `argmin/argmax(dim=...)` 接受无梯度的零维 I64 Tensor。Python 整数协议接受单元素 Bool/I64；维度 Tensor 在自身 Owner 锁中读取，再进入数据 Owner 的原归约事务。沿用原 60017 HIA 归约与原读值、metadata/Version 检查，原 3,071 字节锁内事务和八个原方法体逐字保持，没有增加 Python 数值内核。

独立 SOURCE 运行 `51262525746` 已实际通过：[完整原结果](../continuation/actual_collector_terminal_recovery_v1/scalar-index75-source/4f78938f631f0a3d56c2f4ca72446df21c515ade/root-actual-source-pass.json) 编译 13 个 Python 源、读取 24 个固定输入，通过原 46 项及新增 29 项控制和两项真实文件输出控制。root 已读回完整 223,887 字节子报告、全部 75 项控制及原进程记录。另有 29 个真实 API 对照案例的调用与比较代码等待接入已准入的两冷 Runtime 和固定 Torch；这次 SOURCE 未执行该 API hook，不计为数值通过，也不改变完整合同账本。

## 已核实的有限原生结果

| 范围 | 原作业实际结果 | 原始记录 |
| --- | --- | --- |
| F32 mean 100 案例 | 两冷 native 对固定 Torch 共 200 次比较、14 项 controls、18 份空 Owner 证明通过；原 postvalidator 退出 0 | [完整记录](../continuation/actual_collector_terminal_recovery_v1/mean100-bounded/ff586c2aed13a9ca67a0ffbe75af425df7ae6df4/root-original-finite-pass.json)，运行 `51223493765` |
| argmin / argmax 164 案例 | 328 次比较、8 项 controls、10 份空 Owner 证明通过；原 postvalidator 退出 0 | [完整记录](../continuation/actual_collector_terminal_recovery_v1/arg-reduce-bounded/fe6bb560d70a1c1173ccd5bed5fa0a3d6f0931d6/root-original-finite-pass.json)，运行 `51229726854` |

根端完整读取了固定工作流与作业终端，未单独重新计算两份完整 collection 成员；有限通过记录保持这个证据边界。

## 已确认的失败及修复

### Typed 保存边界

[原始恢复](../continuation/actual_collector_terminal_recovery_v1/typed-permute-repaired-recovery/ba6d303d98ad02d37213fcb60980228111aee3cf/) 表明原 `51205977756` 的 Torch child 退出 0，两个 native child 在完整 suite 返回值保存阶段退出 1。Runtime metadata 的 shape、strides 是 tuple，JSON 后成为 list，原 `base.decode(saved)==returned` 会误拒绝。原文件身份与对象比较写在一个条件中，历史记录没有单独证明前半条件为真。后续 140 次完整编码比较相等属于失败后分析，原资格失败保持。

修复冻结完整编码，保留文件身份检查，核对全部回读字节、decode 后重编码及返回值最终编码。真实原 ProgressAPI、NativeAPI 进度写入方法已经在上述 32 项文件 I/O 控制中实际执行并通过。本次提交把修复和真实 CPython SOURCE 入口接入共同与公共 collector；原数值 suite、计划、比较器和 Owner 判断保持。公共 mean 的历史失败根因仍需独立原始证据。

### Mean151 的 bool 维度

[完整定位记录](../continuation/actual_collector_terminal_recovery_v1/mean151-bounded-recovery/36d731182eb751e1490b81d9cb7a43b32f2e1dcc/root-original-bool-axis-finding.json) 确认固定 Torch 接受形状 `[2,3]`、`dim=(0,True)`、`keepdim=False` 的实际调用。原 `mean-multi-tuple-bool-axis` 计划误列为应抛 TypeError；native 的拒绝恰好符合错误计划，Torch 因未拒绝退出 1。必须修复前端 iterable 维度解析和案例分类，保留该调用，并核对 scalar bool、重复维度等边界。原 `51225591490` 失败保持，恢复程序成功不等于数值通过。

Mean161 修复及独立 SOURCE 工作流现已提交：[完整源码审查](../continuation/public_tensor_f32_multi_axis_mean_integer_v1/frontend-v1/root-source-review.json) 保留原 151 个调用，其中 150 行原案例逐字不变；只纠正序号 142 的错误预期，再添加 10 个案例（包括两个两次 backward 的追踪案例）。前端只在原 exact-int 的 tuple/list 域内接受后续 builtin bool，转换后沿用原 4,725 字节锁内事务；32 个原函数体保持。40 项 SOURCE 控制和新 322/18/22 数值出口等待实际执行。[收集器 SOURCE 与固定 Torch 探针整合审查](../continuation/public_tensor_f32_multi_axis_mean_integer_v1/source-ci-v1/root-collector-and-reference-review.json) 已完成：收集器 CI 将核对 78 个完整输入，并在实际 CPython 中执行原 32/23/49 项控制、新 40 项解析控制和 17 项真实文件序列化控制；独立参考探针有 25 个位置、重复维度和 index-protocol 观察，保留原私有 Torch 安装及完整 custody 检查，其结果不预先设定。实际执行后，frontend `51255575601` 的 40 控制主步骤成功，但末尾完整证据输出触发文件类型、link 数或剩余 512KiB 预算的合取断言，整作业为失败；原文件已完整上传。collector `51256240831` 中实际 driver SOURCE 子进程退出 0，17 项文件序列化控制及 11 个编译通过，78 输入和 46 编译已核对；外层在第 137 行重建 fact/value 字典的等式失败。正在修正 SOURCE 读回与证据输出的整合，保持数值实现、原计划与原失败状态。完整子报告 2,495,001 字节由原作业保留，root 目前读到完整外层报告和序列化报告；[固定 Torch 探针实际记录](../continuation/actual_collector_terminal_recovery_v1/mean161-fixed-reference/bc1fed897e282c1fe5bf0b9128495e6b0e5e8728/root-actual-reference-observations-and-parent-failure.json) 已读回：25 案例中 8 个 forward 返回、17 个按实际类型抛错，7 个 backward 返回，所有输入值、metadata 和 Version 保持。两种后续 bool 轴调用分别返回标量与 `[1,1]`，实际梯度完整保留；首位置 bool 被拒绝，`__index__` 首位置与后位置的实际调用次数分别为 2 与 1。子进程退出 0 且 stderr 为空，但父收集器漏写启动前 `intent.json`，在原 `check_process` 读回时失败；整体运行 `51256240823` 保持失败。修复必须在新执行中先保存原 intent，再通过全部原 readback 检查，不能补造历史文件。

[SOURCE 与启动记录修复](../continuation/public_tensor_f32_multi_axis_mean_integer_v1/source-ci-v1/workflow-repair-v1/root-source-and-intent-repair-review.json) 已完成完整正反还原及 91 文件整合核对，现已推送三个 successor 工作流。前端保留 512KiB 实际渲染预算，用完整文件索引保留超预算文件，并新增两项实际文件控制；collector 用原 `e097` helper 保留完整 fact/value 等式，新增三项真实文件控制；参考探针仅在原启动调用前插入原 `process_intent`。三个实际前置门禁现已全部通过：[前端运行 `51262025864`](../continuation/actual_collector_terminal_recovery_v1/mean161-frontend-source-repaired/cab81c17d0fe36188217a406713ecd0786db0c93/root-actual-source-pass.json) 通过 40 项控制及两项文件输出控制；[收集器运行 `51262025810`](../continuation/actual_collector_terminal_recovery_v1/mean161-collector-source-repaired/cab81c17d0fe36188217a406713ecd0786db0c93/root-actual-source-pass.json) 读取 78 输入、编译 46 个 Python 源，保持原 32/23/49/40/17 控制与 11 个共享编译、一个 smoke，并通过三项原文件事实控制；[固定 Torch 运行 `51262025787`](../continuation/actual_collector_terminal_recovery_v1/mean161-fixed-reference-repaired/cab81c17d0fe36188217a406713ecd0786db0c93/root-actual-reference-pass.json) 完成 25 案例、8 个 forward 返回、17 个抛错、7 个 backward 返回，原子进程和外层监督均退出 0，私有边界 begin/finish 及原 provenance 检查通过。两个 SOURCE 的较大原子报告由 CI 完整读回；root 已读完整外层报告并明确保留未独立读取子报告正文的边界。

[Mean161 原生工作流](../.github/workflows/hia-public-tensor-f32-multi-axis-mean-integer-native.yml) 现已启用，[根端整合审查](../continuation/public_tensor_f32_multi_axis_mean_integer_v1/native-qualification-v1/root-native-activation-review.json) 完整核对 81 个双 checkout 输入、九项整体正反还原、50 个原步骤及 116,150 字节原构建基线。新增三个尾段程序在原生执行前完整编译；清单补齐一个原先遗漏的 postvalidator，实际代码不变。下一项真实出口为 322 次比较、18 项 controls、22 份空 Owner 证明，仍待新原生运行判定。

### Optimizer30 的完整失败报告

[恢复记录](../continuation/actual_collector_terminal_recovery_v1/optimizer30-bounded-recovery/9f57ab9e57dcfe6417065ea2bfdfa60502709a2e/) 已保存。完整诊断报告为 2,775,054 字节，原控制台只给出身份索引，尚不能据此断言具体数值根因。[独立读取工作流](../.github/workflows/hia-optimizer30-complete-recovery-report.yml) 已推送，读取固定 6,228,671 字节恢复 ZIP，核对完整 ZIP digest、目标成员 CRC 和三种内容身份，保留全部原报告及有界完整失败字段。实际读取运行 `51249396157` 已成功核对整个恢复 ZIP 与完整诊断报告。[原始比较定位](../continuation/actual_collector_terminal_recovery_v1/optimizer30-complete-report-followup/e22e85f0c5264e0dd05f48b0ec88dd99eb9cf07e/root-original-strict-comparison-finding.json) 确认三个子进程均退出 0，外层因原始严格比较退出 1，三组比较（包括 native-a 对 native-b）均在 `optimizer/typed-load-f32-moments-to-f64` 失败。后续已读回完整比较帧；另一个案例的预期 missing-lr 异常不作为此处根因。原数值运行仍为失败，没有执行新的 native 或 Torch。

已提交[精确失败帧读取工作流](../.github/workflows/hia-optimizer30-current-failed-case-frames.yml)：沿用同一已核验恢复 ZIP，先执行 9 个实际 CPython SOURCE 控制，再读取三组失败比较的完整左右案例、完整左右 view 和完整错误。保留原比较器及失败状态，不规范化字符串或地址。实际读取作业 `51258265655` 已成功，完整三组 pair 共 144,340 字节全部保留。[逐叶定位](../continuation/actual_collector_terminal_recovery_v1/optimizer30-current-failed-case-frames/2a7c7626c4ca3fb13db1361814abca57405834ae/root-original-single-leaf-comparison-finding.json) 确认三组原 stored comparison view 各只有一个不同叶：`optimizer_state.state[parameter0].metadata.name` 的 generator 表示字符串，包含不同 producer 名称及进程地址。其他 stored view 叶全部相等；原 raw case 仍包含不同 backend、Owner 路径与对象身份，不宣称 raw case 相等。[原视图实际重建工作流](../.github/workflows/hia-optimizer30-original-current-view-source.yml) 及[完整 SOURCE 整合审查](../continuation/optimizer_typed_load_v1/current-view-replay-v1/root-source-integration-review.json) 已提交。它在隔离 CPython 3.12 中加载未修改的原 cases、encoder 和 readback 完整模块，对三组 pair 的六份完整 raw case 调用原 `comparison_view`，要求完整编码逐字重现 stored view、原 case 未改写，且三组原视图继续仅在同一个叶不同。该实际重建通过后，才允许启用针对两个固定 typed-load 案例、保留 raw string 且单叶可逆的新版比较合同；旧数值失败保持。

### 旧 Public11 收集器

旧 `51217321878` / job `158203305827` 的完整 collector 缺少整轮超时。已提交[定向取消工作流](../.github/workflows/hia-one-time-public11-cancel-51217321878.yml)，绑定新公共 SOURCE 的完整实际通过报告与已发布的替代工作流。CI 先实际执行 23 个控制，再两次读取原运行、job、commit、attempt 和 step48；只有完全匹配且仍执行该步骤时才发出一次普通 cancel，已经终态则跳过，不自动重试。[实际取消记录](../continuation/actual_collector_terminal_recovery_v1/old-public11-cancellation/2a7c7626c4ca3fb13db1361814abca57405834ae/root-actual-cancellation-result.json) 已读回：23 项实际 CPython 与文件控制全部通过，七次有界 HTTP 请求中只有一次普通 cancel POST，返回 202；root 再读取原运行已为 `completed / cancelled`。没有 force-cancel，没有修改其他作业，也没有把旧作业改记为通过。

### Main54 / Version16 的挂起

[实际 SOURCE 报告](../continuation/actual_collector_terminal_recovery_v1/permute-bounds-source/9fd8020453087055ac5aa94757518cfe7406240d/actual-source-bindings-report.json) 通过 6 项真实加载/错误 fixture 拒绝控制，工作流 20 个 Python 块也实际编译通过。[有界替代](../continuation/collector_execution_bounds_v1/permute-version-v1/verified-bounded-replacement.json) 已在 `884ef34c` 发布；原 3/2/2 子进程与数值谓词保持，整轮加入 3,600 秒执行、30 秒清理、60 秒封存。旧 `51194937086` 已取消，新 `51246376102` 已在第 51 步压力比较失败。完整 4,246,361 字节终态已一次取回并封存；固定原比较产物为 5,602,704,104 字节，正准备有界成员读取。旧比较规则保持，最终根因依实际完整成员判定。

### 私有分配容量

原成功 Owner 为 1,223,312 字节，加上 `24+64` 封装后为 1,223,400 字节，原 1 MiB 输出区缺少 174,824 字节。[HIA 容量修复及 CI](../continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/ci-v1/all-physical-roster.json) 已发布，只改私有构造器 f6 的五处容量常量，其他 43 函数、输入/workspace 容量、原分配失败搜索和 Owner 判断保持。新输出容量为 `16 MiB+24+64`。[运行 `51230088484` 的完整作业状态](../continuation/actual_collector_terminal_recovery_v1/private-capacity-native/cb43218671edf7a2019cc080233ca19c671797cc/root-workflow-success-and-transport-stop.json) 已为成功：两冷独立分配步骤、原完整出口及产物上传全部成功。唯一一次终态日志读取返回 Transport closed，已保存传输失败并停止该日志重取；完整详细产物尚待独立读取，因此不从绿色作业推定未读到的案例计数。原 SIGILL 精确指令没有据此补写为已定位。 [独立产物读取](../continuation/private_allocation_artifact_readback_v1/root-source-review.json) 已提交：固定原 6,842,352,125 字节 ZIP 的 run/job/artifact 身份，先执行 18 项目标控制及原 12 项 Zip32/Zip64/CRC/HTTP 控制，再在原 16MiB 单成员、64MiB 所选总量和 128MiB 传输限额内读取 12 个明确角色。超限成员保留完整目录元数据和拒绝原因，不声称未读取的内容或整个原 ZIP 的 digest 已核实。[实际读取运行 `51262525745`](../continuation/actual_collector_terminal_recovery_v1/private-allocation-artifact-readback/4f78938f631f0a3d56c2f4ca72446df21c515ade/root-actual-bounded-readback-refusal.json) 的 18 项目标及 12 项原 Range/Zip/CRC 控制通过，五次范围请求读取 15,550,325 字节及 67,213 成员目录，完整取得六个小成员共 390,438 字节。六个大报告因 28–145MB 的实际大小超过原 16MiB 单成员界限而拒绝，必要成员不齐使读取作业保持失败；没有提高预算或把拒绝改记为成功。原 a/b 进程记录中 exit 为 0、stderr 为空、清理完成；大报告、完整 join 和全体案例细节仍未独立读回，正在研究从原小子成员重做完整有限验证。

## 继续闭合的出口

| 范围 | 下一项必要结果 |
| --- | --- |
| 4019 HIA | SOURCE 已通过，执行真实两冷构建、原 mean / typed 数值结果与 join |
| 公共 mean 与 11 接口 | 两个真实 SOURCE 已通过，执行三个独立 collector 与完整 join，取得原计划 452/100/10 的实际记录 |
| Mean161 | 三个实际前置门禁已通过，原生工作流已启用，等待 322 次数值比较 / 18 控制 / 22 空 Owner 结果 |
| Optimizer30 | 完整三失败帧已读回，重放原 comparison_view 并验证单叶可逆的新比较合同 |
| Main54 / Version16 | 有界替代作业的原数值、清理与完整输出 |
| 私有分配 | 两冷原作业已成功，独立读回完整详细产物 |
| 全量 PyTorch | 补齐适用 overload、dtype/layout/device、AD、资源与错误语义，用独立完整验证器闭合固定账本 |

完成的实现和必要核验随即推送远端。原失败记录保持；从真实结果定位 HIA、接口或测试错误，再执行对应完整覆盖。

## Original Main54 / Version16 bounded artifact readback

The exact original run `51246376102`, job `158299689269`, head `884ef34cae066659713c9338044205290dd07a5c` remains failed at comparison step51. The new `hia-permute-gradient-version-original-artifact-readback.yml` workflow reads only artifact `17631594911` and rejects the unrelated unified4005 artifact from the same run. Nine complete source snapshots were bound to the original commit. Root verified all 15 new payload files, all three complete forward/inverse derivations (8 edits each), and 14 unchanged complete Range/ZIP/HTTP/CRC/budget functions and classes.

The workflow must execute 19 fixed-target controls, 10 actual-source metadata guard controls, and the unchanged 12 Range/ZIP controls before read-only artifact access. The 16 MiB member, 64 MiB selected-member and 128 MiB transfer bounds remain fixed. Seven required original report roles are requested; absent or oversized required reports fail recovery and retain their metadata. This is pending actual SOURCE and HTTP execution, does not rerun native or Torch, does not reclassify the original failure, and does not grant complete PyTorch qualification. See `continuation/permute_gradient_version_artifact_readback_v1/root-integration-review.json`.

## Actual single4019 SOURCE and original Optimizer view reconstruction

The actual single4019 reductions SOURCE run `51264576680` at `cf9fa8b7` passed with 415 complete input paths, 169 compiled Python sources, five original package import controls, 40 class source checks, nine rejection controls and two real-file emitter controls. The complete 322389-byte report, 435255-byte stdout, empty stderr and 4353-byte emitter report were recovered byte-for-byte. It constructs no Runtime or Tensor, invokes no native compiler, and does not qualify numerical behavior.

Optimizer original-view SOURCE run `51265133129` at `ddb285e0` passed six calls to the unchanged original projection and encoder. Its three complete rebuilt pairs each retain exactly one differing `parameter0.metadata.name` generator-repr leaf. The original encoded views remain unequal and the earlier numerical failure is unchanged. The complete 85498-byte report is retained. The narrowly versioned two-case observation contract is now published for its original four positive and nine negative SOURCE controls. Its production binding stays `None` until this gate is executed; the later literal activation will pin the actual six-view report and receive its own admission controls. All other view fields retain the original exact encoder comparison.

The complete public4019 native terminal for run `51257196012` is also retained. It failed at build step19 with exit1, after its prebuild SOURCE and32 serialization controls passed. The redirected build stderr is absent from this terminal, so its exact build error remains unestablished independently of the common4019 failure. No native or complete PyTorch admission is inferred from SOURCE success or artifact upload.

## HIA unit57 export closure and original portable SOURCE19

The exact original common4019 build failure has a source-only repair: six existing helper names are added to the complete `main_callforward_3908_v1_57` export line. That one physical unit grows by150 bytes, its local definitions and exports are both53, all function/import bytes remain identical, and the other63 complete units are byte-identical. The aggregate numerical source remains `71227ddd093529ef2ff642cb6550646218dc04dc` /13396449 bytes. Core4019, native4047,9771 signatures and45456 calls remain unchanged; the derived global-export count becomes4030.

Root verified all32 construction outputs, all64 old/new unit routes, all62 core export closures, the full20-part source graph, the constructor/plan/source/workflow literal inverses, and405 current-or-sealed physical paths. An independent reviewer replayed the complete hosted constructor with2521361 checks and reproduced all28 constructed outputs. Those hosted checks are source construction evidence and do not substitute for CPython, HIA compiler or native execution.

The new `hia-f64-mean-avx2-export-closure-source.yml` workflow compiles142 complete Python inputs and3 embedded programs across403 physical inputs. It calls the complete unchanged original `portable.check_sources` on the aggregate plus64 units, and checks six independent missing-export mutations at that original export predicate. Twelve original semantic refusals and one explicitly migrated export-policy refusal produce19 controls; two real-file emitter controls preserve complete output retention under the existing console budget. Actual SOURCE execution and the downstream Runtime/qualifier/collector/heavy identity cascade remain pending. Native activation and canonical qualification remain held. See `continuation/f64_mean_avx2_order_union_v1/export-closure-v1/root-SOURCE19-integration-review.json`.

## Legacy workflow trigger supersession

Publishing the new export-closure namespace exposed an overly broad trigger in four old4019 workflows. Runs `51270340835`, `51270340772`, `51270340899` and `51270340742` at `7696dfad` were queued against unchanged old bindings. Their workflow headers now exclude `export-closure-v1/**` and no longer self-trigger on header-only edits; manual dispatch remains available. Every byte from `permissions:` through the end of each old workflow is preserved.

A one-time helper is scoped to those exact four run/head/workflow tuples. It must pass48 target decision controls before receiving its ephemeral Actions token; it checks each live run twice, skips terminal runs, uses at most one ordinary cancel POST per target, and never retries or force-cancels. The new export SOURCE19 `51270340881`, Mean161 `51267627560`, Version16 readback `51268546473` and Optimizer SOURCE13 `51269128105` are protected. Cancellation is pending execution and will be reported only from actual receipts and fresh run metadata. Existing failures and qualifications remain unchanged.

The old common4019 native workflow also watched the old pipeline workflow file explicitly, so the trigger-header correction created old run `51271173626` at `61c66335`. Its complete job and validation body is now preserved under manual dispatch only. A separate one-target cancellation activation handles only that exact run, with12 decision controls, two fresh identity reads, one ordinary POST maximum and no retry. The earlier four-target activation is unchanged; no replacement SOURCE/native/readback run is included. Both cancellation operations still require actual execution and readback before any cancellation is reported as completed.


## Export-closure native consumers and actual Optimizer HELD13 SOURCE

The six missing HIA exports now propagate through the candidate admission, Runtime loading component, both original suite collectors, joint receipt and serialization bindings. Root replayed all 14 complete native derivations and four SOURCE derivations in both directions, including every prior endpoint. The 18,223-byte admission function and complete 77,672-byte mean / 61,582-byte typed collector function regions are unchanged. All 458 checkout paths were bound against commit 159dd923f289cc8d6c93f55da0b84d9a04a2e82d or 26 new blobs; one 2,227,036-byte wheel inventory explicitly reuses its established whole read with a fresh tree binding.

The new pipeline SOURCE workflow checks 157 declared Python files, eight pipeline modules, seven imports, ten SOURCE groups, 32 original serialization controls, the real gate's valid and invalid-digest cases, and two bounded-emitter controls. Actual pipeline execution remains pending. SOURCE19 push filters now name its 403 inputs exactly, retaining the queued original run and identical permissions/jobs while avoiding repeated runs for later native consumer publications. Heavy native execution still requires both actual SOURCE gates.

Optimizer HELD13 run 51269128105 / job 158369400699 at 659c15337163ffcaa7eb2f85881ebb39b7caae8a succeeded. Root captured its terminal once and reconstructed the complete 129,170-byte report: three actual historical-pair controls, one explicit synthetic reverse-route control and nine negative controls passed; eight Python files compiled and all ten fixed files were checked. The original production comparator was not executed and activation remains held. The separately versioned admitted comparator and full numeric collector are being implemented against this actual evidence.

Canonical full qualification remains 0/2590 native, 0/688 derivatives and 0/17 complete contracts.


## Finite private-allocation discovery and original Main54/Version16 recovery

A separate SOURCE-first private-allocation discovery workflow now targets 111 exact original archive members, requiring all 30 bounded setup/process roles and preserving every present private receipt. Root checked all 25 physical checkout bindings and replayed the complete input, checker and workflow derivations in both directions. The original reader and its 16 MiB member, 64 MiB selected-data and 128 MiB HTTP budgets are unchanged. The planned SOURCE gate has 47 controls. The source-proven maximum-Owner stdout is 16,777,304 bytes, 88 bytes over the original member bound; its complete admission remains blocked. This discovery will only recover and physically recheck bounded original evidence for the subsequent finite replay.

The actual Main54/Version16 recovery run 51268546473 failed correctly under its original bounds. Root independently reconstructed all six parts of its 136,275-byte diagnostic report: all 25 selectors exist, 21 members were read completely, and four reports were refused before member reads (126,665,192; 75,954,910; 19,598,098; and 170,778,620 bytes). The complete original 1,051-byte stderr and 1,999-byte comparison terminal record SEMANTIC_DIFFERENCE_OBSERVED, with empty validation and retention error lists. The differing values remain in the unread large comparison report; no numerical cause or pass is inferred. The original required comparison and resource bounds remain intact.


## Versioned Optimizer observation admission and real numeric collector

The admitted observation contract now binds the complete actual six-view report while retaining all 15,614 bytes of its definition tail. Its separate SOURCE17 program first requires the complete actual HELD13 and six-view reports, then exercises the unchanged original 30-case comparator on explicitly synthetic SOURCE populations. Three positive and fourteen negative controls are required; native/Torch producers are not imported. The workflow independently reopens all SOURCE records and compiles the new numeric collector without executing it. Its 23 exact trigger paths exclude future numeric inputs and heavy workflow files.

The new real numeric collector has been implemented through 15 whole-file edits with a seven-edit comparison-function derivation. Root verified the forward and inverse routes, 16 unchanged original functions, both original native/reference children, original process supervision and failure retention. The eventual numeric run still requires three real population pairs, 90 comparisons, 12 complete view-inverse receipts and eight full Owner journals. Original raw diagnostic views remain retained. All 25 checkout files were read completely and bound to the current tree or 11 new blobs. Actual SOURCE17 and numeric activation remain pending; the prior failed workflow remains failed.
