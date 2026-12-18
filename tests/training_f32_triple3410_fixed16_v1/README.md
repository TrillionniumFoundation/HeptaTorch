# 三层 F32 matmul 的独立固定参考与严格比较

本目录准备与原生测试完全相同的 16 个字面输入计算图：rank 5 和 64，左结合、右结合、共享子图和双分支，两种反向入口。每个结果图有三层 matmul；没有预先写入梯度或输出答案。

## 已取得的结果

对应 HIA 源码为 11,156,613 字节，SHA256 `b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60`。两次全新构建均通过，30 个编译单元、每次 97 个产物逐字节及模式相同。原生映像为 12,562,432 字节，SHA256 `f859ef0cb65642e2ab6e680497ad68437ac751afe8d3a9369cde82d352d8d3d7`。

原有三层观察器的整个 observe 函数保持不变。新映像上的 16 个案例全部通过前向、两轮反向、保留梯度、释放后拒绝与完整 Owner 检查，合计 1,504 个命令帧和 3,008 个 Owner 端点。完整原生报告为 5,507,438 字节，SHA256 `43c7e120aafc127a39df5f4079b1502bb909123b47d8d098a034f3f68fc2afbd`；完整原生报告、16 份逐案例报告、固定参考、完整旧冷构建报告和原始比较报告共 26 份已按完整原字节收录在 `evidence/actual-original14-comparison-v2/complete-reports.json.gz`。该包为 360,625 字节，SHA256 `789b62653e91686b7075dfbde173ec6310d93676dce1ba19b44d417e09e3da45`；解压后为 11,739,537 字节。它保存报告正文，没有包含全部独立命令帧文件。

## 准备参考源码

从仓库根目录执行：

```bash
python3 -I -S -B tests/training_f32_triple3410_fixed16_v1/prepare.py \
  --basis tests/rankn_double_f32_fixed16_v1 \
  --literal-case tests/training_f32_triple3410_fixed16_v1/cases.json \
  --population-check tests/training_f32_triple3410_fixed16_v1/population-check.py \
  --output build/triple3410-fixed16-source
```

输出保留全部原始 30 个参考源码文件。run.py 和 worker.py 的改动只涉及案例类型与报告名称，并用完整文件逆变换验证；原始执行驱动、Tensor 观察器、11 项来源检查、17,467 个私有文件、12,567 个官方成员、原参考锁以及 1,200／1,800 秒时限均保留。这里的源检查没有执行 Torch 或原生映像。

本地准备已经通过。生成参考 source-index.json 的完整身份为 4,211 字节／`d1f702ab4f7d30cd992e6f270f18604f57f1c34dad4047c0677ffdc0f5354fae`。固定 Torch 采集已实际完成，权威状态为 exit 0，完整标准输出和错误流已取回。原始 11 项来源检查以及 17,467 个私有文件的完整前后核验均通过，16 个图全部完成。原锁与超时保持不变；实际参考执行耗时约 93.6 秒，结束后释放原锁。

## 严格比较

compare.py 保留原双层比较器的全部 14 个 Tensor 字段和生命周期谓词；唯一涉及比较循环的修改是实际单案例报告路径。完整原比较器与 17 处显式逆变换一并保留。它需要同目录下由实际采集结果绑定的 config.json，包含原生目录、参考源码、实际参考报告的完整字节数与 SHA256、构建目录、同一字面计划和新的输出目录。缺失的参考身份不能填入推测值。

比较逐项检查输入、前向中间值、两轮梯度、保留的第一轮梯度、种子及释放后的 API 行为。实际比较已执行完成：16 个图、324 个 Tensor 快照、4,536 项字段比较全部一致，差异列表为空，原始生命周期谓词也全部通过。比较只读取已完成的原生与固定参考结果，没有重新运行或修改它们。完整比较报告保留在 `evidence/actual-original14-comparison-v2/complete-comparison-report.json`。

原始比较报告的 `full_cold_and_custody_join_completed` 与 `numerically_qualified` 仍为 false；包含原动态资源采样的新复现与严格归并由 `tests/training_f32_triple3410_shared_v1` 独立验收。不得把无资源采样的旧冷构建报告当作该门已经通过。

本批结果只针对冻结的计算图与指定映像。更深或任意动态图、其他布局与 dtype、全量前端、设备后端和全部 PyTorch 子系统仍需要各自实现及验收。
