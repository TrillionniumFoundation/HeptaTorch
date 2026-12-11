# RReLU Saved 创建次序修复：完整原始证据

本目录发布源码 `8f45be4f6194ed03ea720bd9555b0b9481eb7a0b846816a829fd27a18984d166` 的完整修复证据归档。生产修改及源码验收入口见[已发布实现](../rrelu-saved-order1177-source-20261210/README.md)。本次交付补齐两个原始证据分卷、完整文件目录、恢复程序、实际归档终态和实际 Git blob 上传收据。

## 已保存的内容与范围

归档包含 **2,835 份原始文件、302 个目录、612,938,209 字节逻辑内容**，覆盖 11 个封闭目录。按完整字节去重后为 1,318 个内容对象、313,439,744 字节；压缩流为 14,367,300 字节，分成两个明确排序的卷。完整目录在 `MANIFEST.json.xz`，同一原始 `MANIFEST.json` 也在压缩归档内。

完整保留原生首次失败、三次入口模型失败、最终 Owner 模型、生产源码、创建次序修复、来源检查、原始 stdout/stderr 与进程终态。原始失败不是成功记录。归档作业 `1a264480816-10ced-8234` 实际 exit 0，完整 stdout 2,195 字节、stderr 0 字节，均已确认持久化和 EOF。

独立恢复已重新读取每份原件和每份恢复文件，检查完整字节、模式、路径与 11 个封闭目录的枚举；18 项恢复器反例实际拒绝。内容对象恢复为独立普通单链接文件。原始主机路径是审计标识；恢复器将其映射到新目标的 `restored/` 下，不写回原位置。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| `parts/complete-raw-evidence.tar.xz.part0000` | 9,000,000 | `94f080e0df6695119b0bc92f22d1c6829a10583200ccf84a1d516401d4e76685` |
| `parts/complete-raw-evidence.tar.xz.part0001` | 5,367,300 | `d36bd3174510c321c9526eefe460d8e7819dcf9bb688b8bed4c00820480f1467` |
| 合并后的完整归档 | 14,367,300 | `ba02ff9226eeba0335f2ae4c373fde25352f3d6e4f00f86b44f63445f80b8c3f` |
| `MANIFEST.json.xz` | 91,412 | `af08121a74325f022a3bdb0c0ff16e136e95dacfe352a380e5a371f1c8677e1b` |
| 解压后的 `MANIFEST.json` | 1,468,355 | `97a6fd4979f4dc486c88d74ef4a0db00a2aa83cb8a5355e6994b919201bd6b99` |

## 恢复

在本目录下，按明确次序合并两个卷，然后选用一个不存在的新目标目录：

```sh
cat parts/complete-raw-evidence.tar.xz.part0000 parts/complete-raw-evidence.tar.xz.part0001 > complete-raw-evidence.tar.xz
python3.12 -I -S -B RESTORE.py \\
  --archive complete-raw-evidence.tar.xz \\
  --expected-archive-sha256 ba02ff9226eeba0335f2ae4c373fde25352f3d6e4f00f86b44f63445f80b8c3f \\
  --destination /absolute/new-empty-directory \\
  --expected-manifest-sha256 97a6fd4979f4dc486c88d74ef4a0db00a2aa83cb8a5355e6994b919201bd6b99
```

恢复操作仅还原文件，不执行 HIA、Torch、冷构建或原生数值验证。完整参考环境中外部安装的 12,567 个 Torch 成员并未全部收入本包；所存参考安装身份与元数据不能替代这些实际库文件。

## 收据与验收边界

`report.json`、`parts.json` 和原始 authority 在归档准备完成时记录的 `github_uploaded: false`／同类字段保持原字节。`github-two-archive-blobs-actual-receipts-v1.json` 与 catalog 收据记录后续真实上传。两份完整 transport 记录保存所有分段读取、版本锁定及完整 SHA-256／Git blob SHA-1 检查；所有三个返回的 blob SHA 与预计算值相等。Git 提交将这三个实际对象加入版本树。

源码验收只覆盖已记录的创建次序修复、8 项语义反例／16 次生产拒绝、原始 Owner 复现及完整 800 来源还原。**此归档不授予修复后映像的原生运行资格，不把旧映像结果转移到共同候选，也不增加完整 PyTorch 声明和系统合同的闭合数。** 默认 800 入口保持原状态；后继共同源码须单独完成冷构建、完整原始案例、生命周期、资源与物理回读。
