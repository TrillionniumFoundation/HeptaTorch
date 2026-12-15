# 原270案例在Bool2044后继映像上实际通过

[原始运行49440788231](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49440788231)／job152189397155／attempt1／head`7c5c01c652bef9a7b1d799f629a307cb4ed1d9a6`已completed/success。它重新编译7658源码，得到7,864,320字节的061d映像，并实际运行原270案例与独立官方Torch参考。

| 项目 | 实际结果 |
| --- | --- |
| 完整来源与语法 | 47来源、28 Python模块全部通过 |
| 原800→2044关系 | 800声明类型／结果／effects与全正逆通过；725正文不变、75改动、1,244新增，未把改动体语义视为已证明 |
| 本次冷构建 | 37新对象、38工具过程；ELF SHA256为`061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14` |
| 原始数值执行 | 270案例、284完整帧、13,076个数值比较通过，native与Torch均实际执行 |
| 原拒绝与Owner | 270会话、14个同进程成功前缀／拒绝对、完整Owner与原记录读取通过 |
| 官方参考来源 | 原远程wheel安装与全部11项实时来源条件通过 |
| 执行后回读 | 完整117构建产物、全部47来源及原270物理记录重新读取通过，errors=[] |

这270例仍使用原输入、比较、容差、拒绝和Owner条件。它们不被描述为新的逐位零差异17字段测试；原72转置、4例AD和12例布局的严格17字段结果另有独立记录。旧运行器日志中的历史标签PASS_CURRENT701_ORIGINAL270保留，实际执行身份由新准入器、完整源码与061d映像绑定，未运行旧701应用。

## 原件与独立只读复算

[master.json](master.json)列出完整原件身份。[original-job.log](original-job.log)为64,451字节完整原日志；[original-api-sdk.json](original-api-sdk.json)保留初次观察、终态run/jobs、完整日志回包和artifact元数据。[receiver.js](receiver.js)、[receiver-inputs.json](receiver-inputs.json)与[receiver-result.json](receiver-result.json)提供完整只读复算。ROOT实际执行85 ms，核对原head/run/job/attempt、每个必需步骤、7个唯一结果标记及顺序、全部分母和后验绑定。结果21,025字节，SHA256为`ba800a457b0d887b1a0ff9bdd5651da774bd655125c7539a785cd1c352e59ccd`。

将完整输入传给receiveOriginal270Actual(p,h)，其中h提供UTF8、SHA256和Git blob SHA1；两空格缩进的结果JSON加一个LF必须与完整结果相同。这是对原API和日志的计算，没有重新执行native或Torch，也没有独立解码ZIP中的每份帧和Owner文件。

## 归档和剩余范围

原artifact16833068365为729,739,085字节，SHA256为`8f4f2e1a948013e68daf6cdcd7e0e19ab4395e2e24495ff3f298d12f0a38152a`。CI内层归档41,567成员、missing_inputs=[]，SHA256为`cbda29f6f23ca97b49d2ad854e59f878dff98e9cd2e21f2ebb828427d40e24ae`。ROOT已核元数据，未另行下载完整ZIP；完整物理回放在实际CI中完成。

这是原35组中的base270一组。仍有34组、16,095原案例及额外F64视图1,124例需要迁移和实际执行。新2073多级view源码不继承本次结果。默认800／15和完整合同0／2590、0／688、0／17保持。
