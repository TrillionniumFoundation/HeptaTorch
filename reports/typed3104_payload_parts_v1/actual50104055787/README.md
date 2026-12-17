# 原 case12 完整现场与入口拒绝定位

六个实际接收任务均成功；已重组原始 5,916,036 字节，SHA256 5605c3655dd74c581fd51a8b0098dc4964c16bd6f991097ad313ed09ba4660f4。全部 87 个文件的完整区间及 SHA256 已验证。原字节无损保存在本目录六份完整官方 job 日志中，避免另存一套重复解压副本。

完整语料包括 3 个各 567,952 字节的实际 Owner、6 个原会话文件、16 条原实际 reference 行、16 个原 recipe 字节段、44 个完整原 HIA 函数及 2 份完整索引。完整 requests/responses 流分别为 467,704 和 709,584 字节；1072 对 payload 的 SHA256 全部与原 frames.jsonl 匹配，读取至 EOF。原 owner-witnesses.jsonl 有 2636 条完整记录，cases.jsonl 有 12 个已完成用例。

## 确定的失败位置

唯一实际状态偏差是第 1072 帧：typed-triangle-0012-rank-5-r5-legacy218-1:create-view0，原期望 0、实际 7。前一实际 create-compat 是 221/v1/op7；正常 create-view0 是 218/v1/op1。失败前完整 Owner 的 SHA256 为 044fe941a661cccd1caf3884005ecb5bdc5499bbd53848b2b6f355f06945d43b，物理偏移 4088 的完整 u64 为 220。此前两份完整原 Owner 在同一偏移也为 220。

原 legacy2483_frame_family 把 218/v1 选择为族 217。其 selected 分支要求已有族为 0 或等于新族；220 与 217 冲突，所以返回 u64 MAX。原 entry 随即调用 reply_error(7)。原 request 的完整头满足 frame_valid，Owner 长度满足入口门；原 getw 经 object_address 对低于 2^63 的偏移直接寻址，所以这里不是假设的字段映射。实际正常帧和前一 late-invalid 帧的完整 32 字节回复相同，均为错误 7。

已独立整读原 7,744,000 字节 HIA 源（b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304），与原归档源身份相同；44 个提取函数逐字节偏移匹配。保存的只读源码解释器实际重放两份原请求及完整原 Owner 的族别判定。另有 4 个明确标为反事实的 selector 控制，未作为实机结果。

## 完整重放

complete-replay-inputs.json 给出每份输入的精确路径。将 core、dependencies 和各 JSON/完整日志传给 replay-complete-actual.js 的 replayCompleteActualCase12，返回整个原 payload 的小写 hex 和完整核验收据。索引中的 offset 与 bytes 定位每个完整原文件；二进制不能作为 ASCII 文本解码。

这是旧原始运行的完整失败定位。源码谓词重放没有重新运行原 ELF，也没有授予新版 typed2877 的实机资格。新版 native16 门禁与 native8 真实失败继续分别处理，原始期望 0 与错误 7 均保留。
