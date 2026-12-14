# 2019 函数实现合并与继续开发

本次合并保留当前 closure 分支的 SOURCE、冷构建、原始失败诊断和 transpose_copy 源码工作，并引入最新 main 已收录的 combined-vjp 完整实现、测试和最终运行记录。第二父提交固定为 `b6363c45073aecff1120c1b1b874727da5d5b8ca`；共同祖先为 `60e33e8eb16ad50ec74e9ded5a4855eebbeab871`。

## 已有实际运行

[原完整 CI 49340149596](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49340149596) 的第 1 次运行、任务 `151832853892` 已完成且结论为 success，实际运行提交为 `6f72da2edd17f3458015288f17ebf3da5c727be1`；第二父在其后增加三笔运行证据提交，完整三方比较确认源码、测试和 workflow 身份保持不变。ROOT 已取得并核对完整终态 API、任务记录和原始日志，保存在 [原运行证据](../evidence/combined2019-merge-original-ci-v1/README.md)。

原源码 SHA256 为 `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`，原生映像 SHA256 为 `babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c`。构建记录检查 37 个编译单元和 117 个构建产物；新增 7,646 项 VJP 与事务测试、末尾构建来源复核和原 artifact 上传均成功。原始 24 项输入对以下五个入口分别执行，共 120 次；原始两项 seed-shape 错误保留。

| 入口 | 原始24项中完成数值输出的案例数 |
| --- | ---: |
| combined216 | 22 |
| strict212 | 12 |
| base213 | 16 |
| empty214 | 16 |
| singleton-zero215 | 14 |

这些是对应入口、固定原始输入和该原生映像的实际结果。它们不能扩展为未运行的 dtype、设备、Owner 状态或整个 PyTorch 声明的验收。VJP207–210 的现场完整 Owner 检查及线协议记录保持原范围；本次没有声称完成其独立离线完整 Owner 重放。

## 合并方法

完整三方树比较使用九个实际直接树，覆盖 1,431 个无冲突选择：1,023 项相同、299 项仅当前分支变化、109 项仅第二父分支变化。引入项是 96 个完整不可变子树和 13 个单独文件；源码和测试没有双边冲突，也没有删除项。每个保留子树维持第二父原 Git tree 身份，本次不会声称重新读取每个后代正文。

三个文档冲突为 README、current-audit 和 continuation-plan。保留当前说明并加入本次已验证结论及本文件；另一父提交的完整历史说明仍在原 Git 历史可读。Makefile 仅增加 rankn profile/source/runtime 入口，原默认构建不变。八个引入 workflow 保留原分支触发规则；当前已有的 native-extensions workflow 会对合并后的实际代码作自己的检查。

## 当前边界

- 唯一默认应用源码仍为 `tools/current_runtime/source/`，800 函数、15 单元，整个子树身份保持 `ee99cb90de815e7e3a094278febaf1a91593fa04`。2,019 是候选内部函数数，不是已覆盖 PyTorch API 数。
- 全量 PyTorch 2.15.0 固定验收仍为 0/2,590 原生声明、0/688 导数声明、0/17 完整系统合同。
- 新入口实现显式 VJP。自动反向图遍历、全图梯度累加、广泛算子与设备覆盖仍需继续实现和验收。
- 原独立 own1565 CI 的最终环境检查仍记为 failure；本次合并不覆盖那次失败。
- 原 2019 artifact 为 1,259,803,808 字节，SHA256 `dd1b6f8f2b532f5707ea6a814636201b81e7b36bd5c8657ee59a5af494a19cc2`。其 API 元数据和原成功日志已经取得；完整 ZIP 的独立流式读取与内部证据重放尚待完成。现有成功不能替代这一步。

## 接下来的实现顺序

先闭合完整原 artifact 与实际聚合源码身份，将已保留的 transpose_copy.int / wire168 实现移植到统一后继基线上，并运行相应原生数值、别名与 Owner 生命周期检查。与此同时完成 proc_text EOF 修复的独立环境验证和 own1565 实际冷构建。随后推进自动反向图遍历与梯度累加，按固定 API、dtype、设备及系统合同逐项验收，不把函数数增长当成全量重写完成。
