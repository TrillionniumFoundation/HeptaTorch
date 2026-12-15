# 原F64后继1124案例：成功运行及完整compact回收

原push运行49520215406、job152457421206、attempt1、head118b4651060630d3369852977fda26500062dd3a实际SUCCESS，对应 f64-view2077-original1124-unknown-v2.yml。ROOT重新执行原完整API／日志接收器，48,752字节结果与原接收结果逐字一致。

## 原CI实际范围

| 项目 | 原实际结果 |
| --- | --- |
| 正式源码 | 2077函数、22721块、89254指令、38单元 |
| 双cold | 两套38新对象与链接、78工具过程、120完整产物比较成功 |
| 固定ELF | 7,999,488字节；SHA-256 93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56 |
| 原案例与会话 | 1124案例、1175原生会话、55560帧、391993检查 |
| 官方参考 | 852接受、272几何拒绝，原11来源条件全部复核 |
| 生命周期 | 30198 Owner读取、完整84描述词及八Owner表、原Storage／Version释放检查 |
| 协议 | 17项旧拒绝和2项显式wire111能力后继，共19控制 |

两个Half／BF16 wire111案例按明确的当前能力后继检查成功，仍保存原请求、历史状态7和当前状态0，不将它们记为新增Torch案例。原失败的opcode125／第65帧记录保持；本次成功属于独立unknown后缀999版本。

这些结论来自原完整CI API、作业日志及其原读回结果。compact不含完整native会话帧／Owner正文、实际ELF／全部cold正文或私有安装正文，ROOT没有把本地归档检查记作原native物理reader的重新运行。

## 完整compact回收

原artifact16874301188为11,001,042字节ZIP，SHA-256为5c50156f01862041ebd5cd44159c202f1f4e9d175e14773057db78c7756dd391。六份二进制块均已实际创建并完整远端读取；ROOT再次逐块读取、重组并核对整个ZIP。

ROOT在独立新目录运行未改的read-compact.py：session81260终态cdc2ad实际退出0。所有1577项逻辑成员、1531份普通文件／70,832,157字节、35目录元数据和11个符号链接目标元数据通过，完整TAR与manifest逐字核对，PAX纳秒使用精确整数／Decimal处理。未创建或跟随符号链接，未执行归档中的产品代码。

新的完整1,503,502字节报告仅在新本地ZIP物理身份、恢复根目录与普通文件物理身份上不同；删除这些明确的新本地字段后，整个逻辑报告与原1,501,983字节报告完全一致，原成员元数据和所有正文身份均相同。

## 文件

source-master.json、complete-original-review.json、original-API.json和original-job.log保留原状态与范围。receive-original.js、receiver-inputs.json和receiver-result.json可复现完整日志接收；binary-helper.js提供完整字节身份计算。compact-parts/和zip-binary-manifest.json提供六块完整原ZIP；按offset顺序拼接为compact.zip，再在新目录运行原read-compact.py即可重复transport检查。

root-proof.json、root-transport-result.json、root-transport-comparison.json和root-original-SDK.json保留ROOT实际执行与全量读取。original-SDK/保留原完整传输、六次二进制创建及27次本地范围读取的完整SDK卷。旧PRIMARY下载的UNKNOWN单独保存，未重试。

## 仍开放的范围

789,068,457字节primary artifact16874470455的原下载仍为UNKNOWN，未恢复正文，不用compact补称其缺失内容。此次有限资格仍为固定2077映像、rank容量4、无AD的F64视图与明确协议后继，不授予其它35组、默认800／15、任意rank／AD或完整PyTorch合同。完整合同仍为0/2590、0/688、0/17。
