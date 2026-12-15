# 同一 Bool2044 映像的转置与自动梯度实际验收

[原始运行49435429432](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49435429432)／job152171002384／attempt1／head`920d9c9a1c146228fbaa1822d75fc37edec1d2ed`已completed/success。此目录保存完整原日志、四次原API观察、固定只读检查器、完整输入与结果，以及ROOT独立复算。

## 实际范围

HIA源码SHA256为`7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a`。本次重新编译37个对象并链接所得ELF为7,864,320字节，SHA256为`061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14`。

| 检查族 | 实际分母 | 结果 |
| --- | --- | --- |
| 原72转置配方 | 144生命周期、145原生子进程、9,936快照、168,912字段、16协议拒绝 | 官方独立参考严格17字段比较零差异 |
| 原4自动梯度案例 | 118帧、384 Owner；共同98检查点、466快照、7,922字段 | 完整原记录回放与官方独立参考零差异；108个梯度Version对全部直接相等 |
| 独立12布局／空视图案例 | 168帧、588 Owner、168检查点、564快照、9,588字段 | 原生检查与完整回放均零差异 |
| 来源与执行后绑定 | 78原来源、55 Python AST、35派生运行源、117构建产物 | 实际成功，执行前后绑定通过 |

转置与原四例在本次CI安装固定官方Torch、复制独立解释器并逐一核对12,567份安装成员后重新取得参考。独立十二例使用原官方运行49412348185的完整420,122字节观察，不宣称本次重新执行这十二例的Torch。原72计划与数值、Owner、Version、stride及17字段判定保持；此前480处Bool输出字节差异在这个新映像上消除。旧失败日志和比较报告保留。

## 完整原件与只读复算

- [master.json](master.json)：所有原件的完整字节数、SHA256、Git身份与执行范围。
- [original-job.log](original-job.log)：168,340字节完整作业日志。
- [original-observation4.json](original-observation4.json)：终态run/jobs原API；此前三次观察也完整保留。
- [original-log-and-artifacts-sdk.json](original-log-and-artifacts-sdk.json)：日志及产物元数据的原SDK回包。
- [receiver.js](receiver.js)、[receiver-inputs.json](receiver-inputs.json)、[receiver-result.json](receiver-result.json)：6,157字节只读检查器、200,169字节完整输入、60,799字节结果。
- [root-review.json](root-review.json)：ROOT完整复算、原SDK逐字关联、全部108个Version对。

将完整输入JSON传给`receiveIntegratedRun(p,h)`，其中`h`提供UTF8、SHA256和Git blob SHA1。结果JSON使用两空格缩进并加一个LF，必须与完整结果逐字相同。ROOT已实际执行，结果SHA256为`3629e11f0f48060fca9ec6b880ea852b917135d8d2af4bed30e30520d25c9f8d`。它核对head/run/job/attempt、完整日志顺序、终态和全部报告分母；它没有运行产品或Torch，也没有读取归档中的每份原始记录。

## 归档边界与剩余实现

原artifact16831116599为939,520,842字节，GitHub报告SHA256为`fa425fe89fa4845ab5f788bad401f592b21cd4b873da4bafb68dac1e58850364`。CI内层归档报告42,117成员、missing_inputs=[]、SHA256为`587c24b705af6bf03041ca9431efea0a06042c1916a5d2bc6ca2b5540c41145f`。正常下载工具返回UNKNOWN/Action failed，没有文件引用；[原请求与回包](artifact-download-attempt.json)保留。ROOT未另行下载完整ZIP，也未把日志摘要等同于完整ZIP解码；完整原生记录回放和官方比较由实际CI执行。

默认应用仍为800函数／15单元。原35组16,365例和额外F64视图1,124例正在迁移，须取得后继映像自己的执行结果。通用多级view、任意DAG、高阶自动梯度和完整系统尚未闭合。内部2,044函数及有限案例不增加完整合同闭合数：仍为0／2,590原生声明、0／688导数、0／17系统。
