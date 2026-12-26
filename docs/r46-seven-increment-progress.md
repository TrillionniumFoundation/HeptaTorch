# R46 revision58：七项 HIA 增量、实际门禁与剩余 blocker

本快照以 main 的 [e949865a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e949865a04389c05220a9138f2694d047eb206b8) 为依据。七项增量已发布，组合源码通过静态检查；完整源码准入、冷构建和新镜像行为仍需完成。最新已发布并完成原生验证的镜像继续是 `ee6cebe7`，其原 3918 项与独立 AdamW 124 项分别记账。[机器可读状态](r46-seven-increment-status.json)记录本次身份、范围和未完成项。

## 已推送的七项实现

下表字节数来自这七个目录在 Git 中的完整递归树。代码段和对象变化来自各自固定父版本的实际独立编译记录。

| HIA / 客户端增量 | 提交 | 包内物理文件 / 字节 | 独立代码段变化 | 独立对象变化 |
| --- | --- | ---: | ---: | ---: |
| [Mean 反向共享展开](../tools/current_runtime/ordinary_f32_mean_shared_backward_static_r46_v1/README.md) | [0180362d](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0180362d03e137041925162690000fa768fa2a9a) | 29 / 1,529,029 | -2,865 | -2,936 |
| [query7 固定次数展开](../tools/current_runtime/ordinary_f32_owned_graph_query_fixed_trip_static_r46_v1/README.md) | [a2b8320e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a2b8320ef52437d9324b7febd3f363e44768cea0) | 74 / 5,487,572 | -2,952 | -2,736 |
| [普通 F32 query8 真值入口](../tools/current_runtime/ordinary_f32_scalar_truth_static_r46_v1/README.md) | [b01105a7](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b01105a7603ed0694802ce244898a6dfce246523) | 149 / 13,029,347 | +9,548 | +10,488 |
| [requires_grad 属性赋值](../tools/current_runtime/ordinary_requires_grad_attribute_static_r46_v1/README.md) | [1ffb541f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1ffb541fa7e8103beace1a5fee7267d299a4b3b9) | 49 / 1,717,420 | 无新增对象测量 | 无新增对象测量 |
| [Sum / Mean 构造器共享](../tools/current_runtime/ordinary_f32_sum_mean_shared_constructor_static_r46_v1/README.md) | [636137d6](https://github.com/TrillionniumFoundation/HeptaTorch/commit/636137d66fa18fe0ebee19ae0b3c08041d2e22e5) | 59 / 1,583,650 | -3,600 | -3,352 |
| [图节点分类共享](../tools/current_runtime/ordinary_graph_classification_shared_static_r46_v1/README.md) | [ecca1ad1](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ecca1ad120a313b935238284f0af3e7d83823665) | 63 / 3,293,313 | -5,576 | -5,184 |
| [NLL 共享级联](../tools/current_runtime/ordinary_f32_nll_shared_cascade_static_r46_v1/README.md) | [2d051a86](https://github.com/TrillionniumFoundation/HeptaTorch/commit/2d051a8642645f6427b25e9e7a71d23663e82299) | 88 / 1,496,711 | -14,751 | -14,552 |

七个目录合计 **511 文件 / 28,137,042 字节**。其中 `requires_grad` 包为 49 文件；同一提交还将原 1584 字节属性实现接入当前 `_tensor.py`，使用既有 command 90。新准备的 13 项原生属性回归仍待匹配镜像执行。query8 客户端和原生入口必须成对绑定。

当前全部 25 个 `*_static_r46_v1` 目录合计 **3905 个物理文件 / 298,938,148 字节**。统计包含源码、检查器、历史执行记录和重放材料；文件数不是已完成 PyTorch 契约的数量。

NLL 共享级联保留两个模式的全部 44 块、45 / 76 个有序事件、每模式八处计数位置，以及九处加权维度各自五次独立读取。图分类共享保留原 154 块上下文、152 个其他块和 239 条原始操作；三个布尔值的八种运输组合均有完整检查。两包的原失败、精确修复、全文件逆变换和原编译记录均已保留。

## 七项组合与实际构建边界

七项按 **反向共享 → query7 → query8 → 属性赋值 → Sum/Mean → 图分类 → NLL** 顺序组合，静态结果为 **4415 函数 / 24225 个外部调用 / 64 单元 / 82 源文件 / 14 客户端**。七步的 96 成员正反还原均在组合报告中检查；前五步原记录保持。最终 owner27 有 244 个签名，owner19 有 229 个签名，原 256 签名限制保持。

图分类只替换当前两个分类块，保留前序 query7、query8 及实际分派体。当前组合中的相关函数为 150 块，其中 148 个其他块保持；原 154 块证明继续标明其独立父版本。NLL 直接在未改变的原 owner19 上重放原变换和检查器。两项对完整 owner / 函数映射的交换检查通过，聚合源码末尾追加次序固定。

上述结果是静态组合结果。尚未取得这个 4415 候选的完整 SOURCE 完成记录、65 个冷构建产物、链接镜像或原生行为结果。独立对象节省量不能相加为新镜像大小。图分类路径的栈公式变化为 **+992 字节**；全运行时栈路径仍需实际门禁。原 14 项限制全部保持。

## CI 的实际状态

[五项工作流 51881933808](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51881933808)的五个静态 job 全部成功。加入 NLL 与图分类的[七项工作流 51885160269](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51885160269)已完成 **七项全部成功**。新增 NLL 与图分类的完整 hosted 日志分别为 44,650 和 44,790 字节，均复现原完整报告哈希；七份保存 artifact 的 API 身份已核对。[实际 CI 结果](r46-seven-static-ci-result.json)记录每个 job 与全部步骤结论。

七项工作流逐个运行已发布的声明 CLI，核对固定 LOCK、入口和完整报告哈希，并保存完整日志。新增两项保持每进程 **180 秒 / 4 GiB**；前五项各自原资源界限保持。工作流只由 push 或手动 dispatch 触发，没有周期续研安排。静态 CI 不增加原生资格。

## 当前阻塞的处理

### 完整源码入口的历史物理依赖

此前完整源码恢复执行在历史 CE 输入缺失处以 exit 1 结束。现已按原内容恢复 **1056 个成员、139 份不同内容、347,479,831 字节**，并核对包含 16581 个成员的源码 / 冷构建依赖并集。新文件使用独立目录和当前物理身份；原路径、inode、时间戳及旧终态保留为历史记录。

Conv/Frac 以及上层入口的实际加载路径和物理检查正在显式重新绑定。当前控制准备保留原语义父请求、完整代码逆变换和历史控制函数，并单独检查真正执行的新模块。下一次完整准入须运行原九门、六附加门、Conv、四 V8 donor、三 NLL donor、八容量阶段及七项追加；完成记录必须由该次实际运行产生。

### continuation 的 600 秒批处理超时

[运行 51870459657](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51870459657)在 `build-source-batch-runner-json` 阶段于 **600.049972412 秒**超时，exit **-9**；冷编译尚未开始。原日志中的报告文件清单只能证明文件存在，不能据此宣布第九阶段已进入或前八阶段全部完成。

已定位到源码合并器针对每个 import 重扫同一完整源码的纯计算开销。候选采用固定模式、完整不可变字节键和一次完整成功扫描的有界复用，保留原加载、实际物理读取、异常和资源界限。CPython **3.14** 上两份真实源码、两种原 builder 的十个有限测试通过；原扫描约 31–34 ms 的位置降至约 1.7–2.1 ms。该局部结果仍待 **CPython 3.12 全 64 输入**与原 **600 秒**完整源码门禁验证。

## 全量 PyTorch 重写仍需闭合的 17 类契约

固定目标继续是仓库冻结的 PyTorch `2.15.0`、提交 `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`。完整资格注册表保持 **HOLD：原生 0/2590，导数 0/688，子系统 0/17**。这些数字衡量完整契约准入；已有的有限 CPU 实现和通过案例另有各自记录。

| 原契约 ID | 需完成的领域 | 当前账本状态 |
| --- | --- | --- |
| `module-abi` | 模块与 Tensor ABI | IN_PROGRESS |
| `storage-lifetime` | 存储与生命周期 | IN_PROGRESS |
| `dtype-layout` | 数据类型与布局 | IN_PROGRESS |
| `native-schemas` | 2590 项原生声明及生成变体 | IN_PROGRESS |
| `views-mutation` | 视图、别名与原地修改 | IN_PROGRESS |
| `autodiff-transforms` | 反向、前向、高阶自动微分及变换 | IN_PROGRESS |
| `frontend-dispatch` | 前端、分派与扩展 | IN_PROGRESS |
| `neural-networks` | 神经网络模块及函数 | IN_PROGRESS |
| `optimizers` | 优化器、调度器与状态 | IN_PROGRESS |
| `rng-determinism` | 随机数与确定性 | IN_PROGRESS |
| `serialization` | 序列化与恢复 | OPEN |
| `accelerators` | 加速器设备与执行 | OPEN |
| `distributed` | 分布式通信与训练 | OPEN |
| `compiler-export` | 编译、图捕获与导出 | OPEN |
| `data-pipelines` | 数据加载与多进程 | OPEN |
| `platform-packaging` | 平台、工具链与发行 | IN_PROGRESS |
| `final-integration` | 最终集成与完整验收 | OPEN |

每项完整要求以 [full-acceptance.json](../compatibility/full-acceptance.json) 的冻结文本和[完整契约准入规则](full-contract-qualification.md)为准。后续工作先取得当前七项组合的实际源码与冷构建，再在同一个新镜像及配对客户端上运行原 3918、五个附加群组及独立 AdamW 124，并补上属性、真值、Mean 图身份、所有权和 GC 的原测试入口。其余 dtype、layout、device、AD、编译、分布式和发行契约继续逐项实现与验收。

默认运行时尚未提升。本次没有修改完整目标、关闭未执行门禁或退休旧实现路径。
