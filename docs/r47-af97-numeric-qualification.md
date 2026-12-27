# R47：af97 同镜像数值资格与完整原始记录

## 已完成的范围

原生镜像 `af97b8761f833663feaa6604e8788dc8e4e010cf9937b3713f1bbec728f5bf87`（16,601,088 字节）已在冻结的 19 组原始测试中通过 **3,918 / 3,918**。同一镜像在 canonical 与 matching 两套固定客户端上，各通过 **680 + 444 + 1,464 = 2,588** 项 dtype 测试，六个实际任务合计 **5,176 / 5,176**。

源实现见 [F32 scan no_grad 修复](r47-f32-scan-nograd.md)，首次实现发布提交为 [1d9d066](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1d9d0661422912871e79270ca7792ac5a765e6e3)。本次把该镜像的完整原始资格记录、字节恢复工具及恢复验证一起提交，解决资格记录仅留在执行主机上的可复查性缺口。

| 检查 | 实际结果 | 绑定范围 |
| --- | ---: | --- |
| 原 19 组 | 3,918 / 3,918 | 19 个捕获任务、12 个原比较任务 |
| canonical dtype | 2,588 / 2,588 | 固定 canonical 14 文件 |
| matching dtype | 2,588 / 2,588 | 固定 matching 14 文件 |
| 声明记录恢复 CLI | exit 0 | 124,118 个原路径全部字节与校验值 |
| 恢复工具负例 | 9 / 9 拒绝 | 缺失、重复、错误映射、截断与数据篡改 |
| 远端发布核验 | 101 / 101 | 72,367,269 字节逐文件完整读回 |

测试沿用原始比较器、资源限制、Owner 检查和原生协议回放。dtype 六任务保留 83,580 个完整协议帧和 14,248 次 Owner 读取。canonical 与 matching 的原始外层 stderr 分别为 337 与 328 字节，首个 ComplexHalf 分配警告的类别和完整消息已单独对齐；原逐填充警告断言保持原样。

## 完整记录与本地复查

[记录包](../tools/current_runtime/ordinary_f32_scan_af97_qualification_r47_v1/README.md)以 101 个文本文件保存 124,118 个原始路径、2,595,149,474 字节。63,265 份不同内容按完整字节去重，原路径仍分别绑定长度、SHA256、Git blob SHA1 与内容对象。完整 219 个逻辑记录和 610 个原始传输片段保留；请求、响应、Owner 快照、原始 stdout/stderr、比较报告及失败历史可精确恢复。

从仓库根目录执行：

```sh
python3 -I -S -B tools/current_runtime/ordinary_f32_scan_af97_qualification_r47_v1/verify_records.py --output build/af97-qualification-records
```

该命令的声明资源上限为 1,200 秒、2 GiB，采用流式恢复，默认仅写出 `REPORT.json`。成功状态为 `PASS_EXACT_RECORD_RECONSTRUCTION`。输出目录必须尚不存在。可选 `--write-index` 输出全部原路径索引，`--extract-originals` 写出全部原始文件内容，后者需要额外约 2.6 GB 空间。恢复历史路径时只在输出目录下重建内容。

声明 CLI 的实际任务为 `1a2b593d3d1-d253-391f3`，nonce 为 `e900f64330805ad4b0ff6998490e7b55`，完整 exit 0，stdout/stderr 为 359/0 字节。负例任务为 `1a2b593b154-d253-391ed`，nonce 为 `066f4ea9e47d555a952cadff519467bf`，完整 exit 0，stdout/stderr 为 292/0 字节。[本轮完整说明与实际记录](r47-af97-numeric-qualification.json)保留这两次实际执行的原始六件、完整报告、最新 API 状态及 101 个远端完整字节核验记录。

## 保留的失败与资格边界

首次恢复工具在完成内容恢复后，对原始 `exit.json` 错误地要求 API 专属的 `state` 字段，因此实际 exit 1。修订版分别检查原始 exit 字段和 API 终态字段；首次失败、控制器修订失败及其完整原件保留在记录包中。旧 Mish 失败、ELU 磁盘不足时未确认的执行和独立恢复、历史收集器失败也保留原有身份。

本次 CLI 检查的是既有记录的完整性，未重新运行编译器、原生镜像或 Torch。3,918 与 5,176 两组结果对应上述同一镜像及各自固定客户端；它们不转移到正在开发的 Cast / saved-axis 组合镜像。完整 SOURCE、全 PyTorch 功能等价及长时稳定性资格继续开放，默认开发运行时保持现有选择。

包 namespace tree 为 `fa37b9b74da2649e4ee684d47f172a6642602cba`。发布前已从 GitHub 完整读取其全部 101 个 blob，分别核对长度、SHA256 与 Git blob SHA1，并核对完整递归树的文件集合。
