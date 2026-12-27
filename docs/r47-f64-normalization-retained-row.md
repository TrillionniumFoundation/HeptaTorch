# R47：F64 归一化节点的引用保留与释放

## 修复

`typedclone2711_previous_tensor_row_release` 新增四条 HIA 指令，在已有引用保留分支识别 Softmax／LogSoftmax 的节点种类 20、21。存活的梯度边仍需保留这些行；先前遗漏这两类节点，导致数值计算完成后的清理失败。

修改保留原 `f64ad_node_valid`、完整入引用计数和释放规则。只有这一个函数及 owner04 对象改变，其余 4443 个函数、28 个客户端、64 模块依赖和全部 14 项原资源限制保持。公开 before／after 是完整函数，独立检查器验证正逆与完整源码端点。

## 同镜像实际验收

| 原始验收 | 结果 |
| --- | --- |
| 64 次编译＋1 次链接 | 全部退出 0 |
| hardsigmoid 160＋32、hardswish 160＋32 | 384／384 通过 |
| 父版本通过数 | 272／384 |
| 修复的清理失败 | 112 |
| 已有通过回退 | 0 |
| 原数值字段与位模式 | 全 384 项保持 |
| 完整原始帧 | 349,152 |
| 完整 Owner 读取 | 1,760 |
| 原生进程终态 | 768 次均完成 |

镜像 `caafcd3b1730af96b514beae1ab42df076ea8d9f4981c76f6bb5778a384d3617` 为 16,760,832 字节，保持原 16 MiB 上限。数值比较、精度和原始种群均未修改。

## 可重建源码包

```sh
python3 -I -S -B tools/current_runtime/f64_normalization_retained_row_r47_v1/materialize.py \
  --parent-package tools/current_runtime/combined_view_geometry_f64_r47_v1 \
  --output /absolute/fresh/output
```

68 文件共 2,778,859 字节，固定引用已公开的 52 文件父包；输出完整 82 个源码与两个各 14 文件客户端。全部 Git blob 已完整回读、核验字节数与 SHA-256／Git SHA-1，递归 tree 重算为 `928dcd931bc9d6f290f92990fac8ef1038a6a5c6`。

实际默认 CLI `1a2b6f955f5-d253-3cb63` 在原 300 秒／2 GiB 上限退出 0，stdout 1531 字节，stderr 为空，无 stdin。完整请求、退出见证和 API 双流已核验，见 [实际执行记录](r47-f64-normalization-retained-row-cli.json)。命令重建源码并重新计算归档中的原 384 数值比较，不启动原生程序、编译器或 Torch。

大型原始帧／Owner 归档另行保留，完整归档的默认命令已实际重验这些原件。这个较小的公开包包含无损控制、报告、比较记录和外部原件索引；原件范围在包内明确记录。

完整原 3918 在本镜像上的其余任务继续执行。当前资格只覆盖以上 384 与原冷构建；不扩展为完整 SOURCE、全 PyTorch、canonical 或其他独立镜像的资格。见 [发布清单](r47-f64-normalization-retained-row.json)。
