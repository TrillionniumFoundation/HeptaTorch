# 旧 R5 combined 实际终结核查

## 运行归属

Run **50988887569**、job **157420568630** 在 commit `4add513c35e1c81c8e33bf430c328d158df23b91` 上实际终结，run 与 job 均为 **failure**。这是旧 R5 的 combined 运行；它不能用来判定后继 R7 或 R8 的修复是否通过。

[完整运行页面](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50988887569)。

原始完整 terminal 只获取一次，保存为 `complete-terminal.log`：**956,844 B**，SHA-256 `e5c9ae57650bf98079903315a9d69c9b3a4325e94b3b75b002e9fe6cb93cd2c0`。没有删节、重排或只保留错误尾部。

## 实际完成与失败

Steps 1–46 全部成功，覆盖既有 SOURCE、工具链、低层 native/reference、dtype 和安装阶段。以下失败和跳过均由实际 job metadata 及完整终端共同确认：

| 步骤 | 结果 | 实际定位 |
|---|---|---|
| 47 original135 | 失败 | optimizer/a 构造 Parameter；`heptatorch/tensors.py:1391` 的 detach / leaf flag 同一 Owner frame 后置条件失败 |
| 48–51 | 跳过 | typed126、MSE-shared、reductions19、scalar61 依赖前一步成功；其报告实际未创建 |
| 52 retained-root Saved | 失败 | 完成原生 case 观测后，worker:245 的完整 request/response journal 核对失败 |
| 53 view5 | 失败 | 第一个非零 view case 的 backward opcode57 返回 status9 |
| 54 Sub12 | 失败 | 写入 `new-image-before.json` 的 proof 超过保留的16MiB成员上限，实际比较数0 |
| 55 Sub18 | 失败 | 相同 proof 写入阶段触发16MiB成员上限，尚未进入后续数值阶段 |
| 56 MSE binary20 | 失败 | 相同 proof 写入阶段触发16MiB成员上限，尚未进入后续数值阶段 |

Steps 57–65 的诊断、归档、上传及最终化完成；step61 的上传重试因不需要而跳过。成功归档没有改变计算失败结论。

## Saved 与 view 的关键区别

Saved 的完整投影保留了一次完整原生 case 观测。诊断主动修改 target，使它的 Version 从0变为1；随后 backward opcode57 返回 **status6**。retained root gradient 的 binary64 word 为 `bfe8000000000000`（−0.75），input gradient 与 target gradient 均为 null。

这一 Saved 版本拒绝属于主动 mutation 后的观测。该 worker 的失败原因是之后的 journal 完整性核对，不应通过吞掉 status6 或将其改成成功来修复。整个 native/Torch 诊断没有完成，实际比较数为0。

View 失败是另一个问题：case `scalar-to-one-independent-target-none-nonzero`，ordinal0，保留进度 `BEFORE_BACKWARD`，实际 native frame85 的 opcode57 返回 **status9**。这条轨迹没有产生完整五例比较。

三个 proof-cap 失败均发生于各 runner 的 line38 写入完整 admission proof，随后 common.py:45 的 `len(raw)<=1<<24` 拒绝。只有 Sub12 的投影在本终端明确提供了 comparison count0；Sub18 与 MSE20 的完整报告没有投影到终端，因此未虚构它们的报告计数。

## 实际旧源码与映像

三个独立诊断一致绑定：

- Source：**13,317,010 B**，SHA-256 `043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb`。
- Native image：**14,888,960 B**，SHA-256 `c8dee2f67a853240bd8644cb65fa39f589547b881d2662742e159fa2810637b7`。

这些身份属于旧 R5；R8 使用不同的完整 SOURCE 身份，必须以 R8 自己的实际运行评价。

## 完整诊断投影与可重放解析

日志中的4个投影均完整重组，保留为单独 JSON 文件：

| 投影 | 字节数 | 有序chunks |
|---|---:|---:|
| original135 selected fields | 205 | 1 |
| retained-root Saved selected fields | 223,819 | 55 |
| view5 selected fields | 137,335 | 34 |
| Sub12 selected fields | 1,424 | 1 |

全部91个 chunks 的 index 连续；重组文件的完整 bytes / SHA-256 与 BEGIN、END 两端声明一致。含 BEGIN、CHUNK、END 的实际运输文字总数 **396,688 B**，与 transport terminal 完全相同。原始退出码未重分类，原始报告未改写，运输层没有授予资格。

这些是**完整的已选择字段投影**，不是原始约57MB报告的全体内容。原始大报告身份保留在 manifest 与分析结果中；没有下载其完整 artifact。

`parse-complete-terminal.js` 和 `fixed-analysis-input.json` 固定了完整日志、run/jobs/artifacts metadata 及4个实际投影。解析保留全部9份真实 traceback 的完整原始文字与行跨度。236项完整性/范围核对通过，反转输入角色顺序复放后，整个 **107,764 B** 分析结果逐字相同。

## 后续核验

该结果再次确认旧 R5 的 Parameter 回包、Saved journal、view audit 次序及大 proof 物理存储问题。后继修复应保持原数值、Owner、Saved 和文件上限谓词，并在新 SOURCE / 新 image 上通过同一套实际 gates。本次记录不对 R7 或 R8 授予数值资格。

实际3个已最终化 artifacts 的身份在 `complete-artifacts.json` 与 `actual-outcome.json` 中；其 ZIP 未下载或独立复跑。
