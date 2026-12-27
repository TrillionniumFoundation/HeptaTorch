# HIA 半精度源视图与单元容量修复

本增量公开可审查的完整 HIA 函数及已取得的静态记录。此前 half18 与 CDE 四指令修复组合后，`scan3920v1_27` 为 8297 条指令，超过原 8192 上限。共享纯类型谓词和同一基本块内的 u64 常量复用使该单元降至 **8165 条、254 个签名**；全部十四项资源限制保持。

## 已实际执行的部分

原静态任务 `1a2b7bb91bd-d253-3e0db`，nonce `fd5073d67d44aefce571fdade278ab5f`，在声明 180 秒／2 GiB 内完整退出 0，stdout 1120 字节、stderr 0。完整提交控制、请求、API 返回文本、五处精确谓词区域及可用的父函数全文保存在[源码包](../tools/current_runtime/half_view_capacity_source_r47_v1/README.md)。

原 435653 字节等价证明、完整 source82 逆变换、最终源索引和原执行六件记录尚未从断连主机全文取回。现有记录支持静态容量结果；冷构建、镜像大小和原生资格继续待验。

## 剩余 32 项源视图的代码

原 96 项 Float8 目标中剩余的 32 项在转换之前失败：八项 rank-1 `as_strided`、二十四项 rank-2 至 rank-4 `permute`。本包包含 **11 个完整函数增量、两个完整 helper**，接入既有 typed half view 和 backward 路径。根代理已检查全部 11 个整函数正反替换和完整 Git 字节身份。

这些函数保留为明确的 draft 变体。组合时须保留 CDE query 的三处区域、F64 root-self 分支和独立的 Cast 父节点修复；不能用旧函数全文覆盖新修复。当前草稿尚未通过完整解析、原 64＋1 冷构建及原 318 比较。具体代码、基线与完整逆变换见 `VIEW32_DRAFT_WITH_WHOLE_FUNCTION_INVERSES.json`。

## 交付与下一验收

20 个文件共 990047 字节，均已从 Git 全文回读并核对 SHA-256、Git blob 身份；递归成员及子树 `1219f99720765dc17d6b3bd797fe81409f7d196c` 已独立重算。

`VERIFY_CACHED_CODE.py` 的 Python 入口尚未执行；根代理已执行对应的 JavaScript 全字节与整函数逆变换检查。恢复执行后先取原任务六件及证明，再在原 64 单元、16 MiB 镜像和十四项上限内完成组合冷构建及完整 318 比较、Owner 与 wire replay。默认 profile、完整 SOURCE 和全 PyTorch 目标仍开放。机器记录见[本轮发布记录](r47-half-capacity-and-822e-recovery.json)。
