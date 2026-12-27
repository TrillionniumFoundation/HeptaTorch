# F64 保留行清理修复：原始 3918 项完整回归

已发布的四条 HIA 指令修复现已完成同镜像原始 3918 项：**3918 匹配、0 失败**。本次提交公开完整记录及便携核验入口；源码变更见[保留行清理实现](r47-f64-normalization-retained-row.md)，对应 68 文件源码包已发布。

## 实际镜像与原始范围

资格绑定 `caafcd3b1730af96b514beae1ab42df076ea8d9f4981c76f6bb5778a384d3617`，16,760,832 字节。该实现修复归一化后激活结果的保留行引用释放，四条新增 HIA 指令位于原有单函数；原先四组 384 中的 112 项清理失败已消除，数值与位模式保持。此次在该镜像执行全部 19 组，完成 19 个原始采集及 12 个比较任务，31 个实际进程均完整退出 0。

| 核验范围 | 实际结果 |
| --- | ---: |
| 原始测试人口 | 3918 / 3918 匹配 |
| 原始任务 | 31 个全部退出 0 |
| 完整控制器、输入及运行请求正反变换 | 93 份 |
| 原始组比较 | 19 组全部通过 |
| 完整 Owner 读取 | 20,444 次 |
| 全量产物读取 | 101,039 件，2,159,843,326 字节 |

原始控制器主体、完整比较器函数及全部 14 项限制保持。完整收集器重新核对原始比较结果、Owner 索引、全部八张表及原生传输记录。31 个任务的完整 request、stdin、exit、witness、stdout、stderr、API 状态和分页双流原文均保留，93 份完整正反变换将控制器、输入和实际运行请求逐一绑定。

## 保留的历史失败

原 `feeb` 镜像的结果仍为 3806 匹配、112 失败；旧四个失败任务、112 项完整失败观察、缺失 Owner 的原始状态及对应 99,807 件产物索引均保留。当前镜像准备期间的 10 个启动／准备失败也保留完整实际记录。它们与当前 3918 全过的实际镜像分别绑定。

## 公开核验

61 文件、11,408,310 字节的[完整记录包](../tools/current_runtime/f64_normalization_retained_row_original3918_records_r47_v1/README.md)已逐文件从远端读取完整内容，核对字节数、SHA256、Git blob SHA1，并独立重算命名空间 tree：

`a6d65bbe584f0a663623c870d1619029fe6e697e`

从 checkout 执行：

```sh
python3 -I -S -B tools/current_runtime/f64_normalization_retained_row_original3918_records_r47_v1/verify_records.py \
  --output /absolute/new/output
```

声明的 600 秒／2 GiB 命令已实际退出 0，未提供 stdin；stdout 361 字节、stderr 0 字节。根协调器独立核对原始五文件、API 状态、完整双流与终态见证，详见[CLI 完整记录](r47-f64-normalization-original3918-cli.json)。该便携命令核验既有记录及原始比较器内容；原始 wire／Owner 大文件保留在执行主机，命令不重新执行原生测试。

完整机器记录见[r47-f64-normalization-original3918.json](r47-f64-normalization-original3918.json)。本结果只适用于上述 caaf 镜像。None＋117＋D＋E 与此四指令修复的源码组合及同镜像回归继续进行；默认 development 整合、完整 SOURCE 与全 PyTorch 合同继续开放。
