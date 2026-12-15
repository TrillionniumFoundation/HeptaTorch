# 独立十二例原生与完整回放：实际成功

实际 [run 49430378184](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49430378184)、job `152153662596`、attempt 1，提交 `9b628ffb9c41ae378ee9f02dfd72a2310edc16c6`，已 completed/success。

固定 c068 源码与 97fa ELF 在修正两处缺空格的脚本后，实际通过 40 件来源身份、28 件 Python AST、15 件运行源生成、37 个新对象及一次链接。12 个原生子进程均正常退出，随后完整回放同一批原始帧和 Owner 记录。

| 范围 | 原生与完整回放各自实测 |
| --- | ---: |
| 独立案例 | 12 |
| 协议帧 | 168 |
| Owner 读取 | 588 |
| 检查点 | 168 |
| 语义快照 | 564 |
| 直接比较字段 | 9,588（564 × 17） |
| 差异 | 0 |

执行后重新核对全部 117 件构建产物、40 件原源码和 15 件生成运行源。每个案例均保留 14 帧、49 次 Owner 读取、14 检查点、47 快照、799 字段，12 个案例分别覆盖 Half/BF16、三种 singleton 步长与非空/空视图。Version、strides 和对象关系均直接比较。

官方参考使用原成功运行 49412348185 的 420,122 字节完整观察，身份不变；本次未重新执行官方 Torch 或原四例。此处只授予 c068/97fa 的独立十二例结果，新 Bool 修复源码 7658/映像 061d 必须另行执行同映像检查。默认 800/15 和完整合同 0/2590、0/688、0/17 不变。

## 原件与独立核验

- [master.json](master.json)：实际身份、全部证据与重现入口。
- [originals-and-verifier.json](originals-and-verifier.json)：原 API 观察、完整日志、校验器、原输入和实际结果。
- [actual-job.log](actual-job.log)：98,095 字节完整原日志。
- [verify-original.js](verify-original.js) 与 [verified-result.json](verified-result.json)：8,622 字节校验器和完整结果。
- [root-review.json](root-review.json)：ROOT 读取全部正文并实际执行同一校验器，结果与原记录逐字规范相等；独立核对已发布的修后 contract 和完整 40 输入表。

实际 artifact `16829720100` 为 21,786,954 字节，SHA256 `0f4fb093b9a7b940eeda717d924b294d638368c7a1183bbefc30f438a9c8d686`；归档包含 695 个成员。CI 执行了物理读取、完整原始记录回放和严格比较；ROOT 此处核验完整原日志与 API，没有另外下载 ZIP 或全部原生二进制记录正文。纳秒时间身份以原始 JSON 字符串为准。

[此前 AST 失败和最小修复](../typed-autograd217-boundary12-ci-v1/README.md)保留原状；成功结果没有改写原失败。所有实际输出与归档身份均分别记录。
