# 高维 backward 种子错误：完整 3043 项对照

## 代码变更

本增量修复 matching 客户端的 `Tensor.backward`：原生 HIA 命令以状态 2 拒绝高维 F64 输出的显式梯度种子后，客户端读取实际输出与种子的形状、dtype，生成对应的 PyTorch `RuntimeError`。形状不匹配优先于复数 dtype 不匹配，警告仍在原有位置发出。

整个方法由 5,519 字节变为 6,929 字节。完整方法、文件和正反变换均保留；全部 82 个 HIA 源文件、canonical 的 14 个文件及 matching 的另外 13 个文件保持原字节。数值与梯度运算仍由原生 HIA 执行。

源码与复现入口：[84 文件增量包](../tools/current_runtime/highrank_backward_seed_errors_r47_v1/README.md)。

## 同镜像完整结果

原生镜像为 `9b608102e8b0748f62d122481af1dbbac0657550347cf803301560e2305704d8`，16,769,024 字节。原始 3,043 项计划、参考、严格比较器、1200 秒／4 GiB 外层资源及原生请求／重放期限均保持。

| 指标 | 原版本 | 本增量 |
| --- | ---: | ---: |
| 完整观察 | 3,043 | 3,043 |
| 匹配观察 | 159 | 163 |
| 剩余不匹配 | 2,884 | 2,880 |
| 不同字段 | 5,392 | 5,380 |

新增匹配为 2788、2789、2790、2791。变化是四次首次 backward 异常的 message、qualified_type、type 共 12 个字段；其他 3,039 项完整观察逐字相同。每个目标的两次后续合法 backward 也保留在完整比较中。匹配回退为 0。

原始比较进程保留退出码 1。它完成全部 24 批、48 个清洁结束的原生／重放进程、231,159 帧及 12,957 次完整 Owner 读取。独立收集重新读取 17,015 件产物（521,638,787 字节），解码八张表和全部活动 84-word 描述符，并验证释放终态与完整请求／响应重放。

## 公开复现

从包含固定父包的 checkout 执行：

```sh
python3 -I -S -B tools/current_runtime/highrank_backward_seed_errors_r47_v1/materialize.py \
  --output /absolute/new/output
```

命令需要新的输出目录；可用 `--parent-package` 指定已发布的 `owned_rankn_accumulator_export_r47_v1`。声明资源为 600 秒、4 GiB。它重建全部 82 源与 28 客户端，核对完整方法正反变换，读取全部归档字节并重新计算原始 3,043 项比较。

该命令已实际退出 0；[完整原始执行记录](r47-highrank-backward-seed-errors-cli.json)保留未提供 stdin 的原请求、退出记录、见证及 API 双流。84 个远端 Git blob 的完整 UTF-8 字节、SHA-256、Git SHA-1 和命名空间 tree 均经根协调器独立核对。

归档保留完整原始观察、差异、参考、计划、控制器正反变换、七个实际任务记录、失败准备及全部宿主产物索引。原始 wire／Owner 文件仍保留在记录的执行主机；公开命令验证既有完整收集记录，不产生新的原生运行。

## 后续整合

这组结果绑定上述 9b608102 镜像。None＋117＋公有句柄＋F64 填充的组合镜像已另行完成 58／raw144／raw54 与 175／3043；F64 释放镜像的 3918 项也已完成。将本方法修复接入这些源码后，仍须以组合后的实际客户端和镜像重新运行对应完整测试。

完整 SOURCE、默认 development 入口整合、完整 PyTorch 合同继续开放。发布数据见[机器可读记录](r47-highrank-backward-seed-errors.json)。
