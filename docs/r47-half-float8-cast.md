# R47：half/BFloat16 → Float8 原生转换增量

## 本批结果

原固定 318 项的完整匹配从 **94 提升到 158**，新增 **64** 项，原 94 项全部保留，零匹配回退。96 项 Float8 目标中 64 项匹配、32 项仍有差异；所有非 Float8 目标的完整观察逐字不变。

| 原始 318 项 | half17 | half18 |
| --- | ---: | ---: |
| 完整字段匹配 | 94 | 158 |
| 存在差异 | 224 | 160 |
| 不同字段 | 255 | 191 |

完整原生比较因此仍以 **exit 1** 结束，日志完整，未超时。这个退出码及所有未匹配观察均保留。

## HIA 实现

在已发布 half17 的精确源码上修改十一项完整 HIA 函数，累计十八项函数改动。低维 half/BFloat16 源 dtype 5/6 经既有 ToCopy 图节点转换到 Float8 dtype 14–17；数值转换调用原有 HIA `rankn_to_copy_value`。匹配客户端只有两处 owned 图传输准入改动，其余十三文件和 canonical 全十四文件保持原字节。

包完整核对 82 项源码及两套十四文件客户端，保存全函数、全文件、manifest 的正反变换，并验证原 64 个编译单元及十四项限制。独立控制流检查覆盖 21,168 条公开路由、2,100 组谓词、504 条分配轨迹、288 条既有复制轨迹及 288 条 Float8 委托转换轨迹。

## 实际运行与原始记录

- 冷构建 `1a2b7748018-d253-3d8ea`：原 64 次编译和一次链接均成功。
- 原生镜像：16,744,448 字节，SHA256 `c377ba348a864dc0e0f5a72d551eaa4b3e62b601f66b8ba2f830e2843663a3d1`。
- 原 318 项运行 `1a2b785e8c7-d253-3da80`：沿用 1,200 秒／4 GiB，完整退出 1；三批产生 188,695 帧、2,211 次完整 Owner 读取、六个正常退出的原生与重放进程，所有请求与响应逐字回放一致。
- 完整收件 `1a2b7997c7d-d253-3dc5c` 实际退出 0。全部 3,843 件原产物、215,034,175 字节具有完整身份索引；大产物没有上传到 GitHub，其当前主机留存状态不作为永久保存保证。

第一次运行因 ENOSPC 记录失败，监管器看到 897 字节 stderr 却未写入，日志不完整。该失败、可得原进程记录及 1,499 件部分产物索引均保留，未计为通过。随后收件遇到旧 half17 观察文件缺失；从已发布记录精确恢复原 2,834,975 字节，并保存独立读取重定位及完整控制正反变换。

## 复现和发布核验

目录 [lowrank_half_float8_cast_r47_v1](../tools/current_runtime/lowrank_half_float8_cast_r47_v1/README.md) 含 **75 文件／5,582,848 字节**，可无损恢复 **63 份完整逻辑记录／175,042,726 字节**。先按已发布 half17 包重建父 assembly，再运行：

```sh
python3 -I -S -B tools/current_runtime/lowrank_half_float8_cast_r47_v1/apply.py \
  --base-assembly /absolute/path/to/half17-output/assembly \
  --output /absolute/path/to/fresh-half18-output
```

该入口实际作业 `1a2b7a1559f-d253-3dd6b` 沿用声明的 300 秒／2 GiB、无 stdin，完整退出 0，重建全部源码和客户端，并用原比较器重新计算完整 318 项。此入口执行源码及记录核验。

root 已全文读取全部 75 个 Git blob，分别核对长度、SHA256 与 Git blob SHA1；独立重算并核对递归子树 `5f746a64ced84bc346c3c3bafcceb6cc49b07ff6`。原五件实际 CLI 文件、nonce、退出见证与实时 API 日志一致，详见 [完整 CLI 记录](r47-half-float8-cast-cli.json) 与 [机器可读发布记录](r47-half-float8-cast.json)。

## 继续闭合的合同

32 个 Float8 目标失败发生在 cast 前的源视图：八个 rank-1 as_strided 和二十四个 rank-2–4 permute。half18 与当前 822e 组合还需通过原逐单元容量门及组合后的原生验收。默认 profile、完整 SOURCE 与完整 PyTorch 资格继续保持开放。
