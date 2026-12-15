# 共同2303：原生与独立官方完整对照

本批验收已发布的 Saved60001＋narrow_copy60002 共同HIA源码。源码包含2303个内部函数，为 `bff511af98a3dbd7c86da4f2ef6aa1ac4bb878f8`，7,187,397 B，SHA-256 `20dcabfcdd51ff619f20cce4f2eb3c7cbb53264b71904d0a3443a60c5e699c1f`。以下共同版本原生测试使用自身42对象冷构建产生的8,781,824 B ELF，SHA-256 `2a153c1cb2546d8a3a06f4df8e61e3a42b035824ed0394b2857688e518c08c49`。

| 已实际完成的范围 | 原生与完整记录重放 | 独立官方比较 |
| --- | --- | --- |
| Saved AD叶20例 | native与pure均0；1320帧、4220 Owner、620控制、2670快照 | 45390快照字段、5165项四向关系、200 Saved事件、80次unpack、80次Version拒绝及1030项梯度观察；差异0 |
| narrow72配方×两释放顺序 | native与pure均0；144生命周期、2160帧、3168 Owner、1152快照 | 19584字段、432 Storage关系、720错误类别、288释放检查；差异0、Version例外0 |
| 共存16例 | native与pure均0；1088帧、3314 Owner、72次八表全审计 | 同映像兼容性验证，没有新增官方数值资格 |

Saved保留真实叶Tensor与.grad、私有hold、版本拒绝、两释放序及全部有向身份关系。narrow有限域为六dtype、rank1–64、noAD。共存包含family／220／221、Half/BF16 rank5／64、同F32 Saved和optimizer的不同生命周期顺序，以及kind-3真实两步与独立momentum、narrow组合。

## 原件与独立复核

[完整报告](root/complete-records-review.json)记录ROOT对九个原XZ／TAR档案的实际完整读取：9045正规文件、94,011,799 B。26份载体、完整压缩流、成员字节／SHA-256／Git身份／mode、原进程三流和全部三份失败共存档案均保留。

三次共存修正只改变测试预期：optimizer state额外私有引用、原typed AD lookup确切错误9、已有momentum的两次Version变化。HIA与ELF不变。Saved pure及比较器仅更新来源身份字面值；其中一个pure来源常量在函数内，因此不能声称每个pure函数正文逐字不变。narrow只在同一个reference函数替换两条归档准入读取语句；完整4706 B main、17字段、错误和Storage关系判断保持。ROOT两次过强检查断言的原exit1与完整修正也已保留，未重跑旧产品进程。

Saved官方来源为run49524736400／artifact16877146291；narrow来源为run49572840056／job152642756484／attempt1。它们是独立官方运行与共同2303的严格比较，不属于共同2303同次正式CI。

ROOT另以两个原只读恢复器实际exit0，从32份载体重组26,387,108 B原narrow compact ZIP；核157 payload项、113正文、37,780,365 B、144观察和37527原完整census。86,967 B恢复报告与原报告逐字一致，完整安装前后清单相等。compact明确省略wheel、私有解释器和安装成员二进制正文；恢复后的inode与原历史物理metadata不混同。

## 独立2296正式CI

[完整API](formal2296-native20/original-api.json)、[6,298,045 B原日志](formal2296-native20/original-job.log)和[ROOT独立状态读取](formal2296-native20/root-success-observation.json)确认run49579909879／job152668136714／attempt1在提交`f649c9e2ae739b2b33f05c2c2814f2e515f8a0c4`实际SUCCESS。SOURCE、双42及全132产物pair、native20、pure、官方20、17字段／关系／梯度比较及最终来源检查全部success；两个artifact重试步骤跳过。其完整compact与receiver复现材料由独立后续批次验收，不转授共同2303或未来2352。

## 文件与剩余范围

`archives/`保存九原档索引、26载体与两独立manifest。`source-reviews/`保存九份完整前后源码与准入审阅。`saved20/`、`coexist16/`、`narrow144/`包含实际master、完整比较结果及读取器。`official60002/`包含原ZIP32载体、恢复器与完整观察。`root/`包含独立读取器、SDK、结果、绑定及失败。所有正文身份见`publication-manifest.json`；原读取器内的绝对路径仅标识其实际运行环境。

共同2303第二cold与同次正式SOURCE／双cold／官方入口仍待执行。select_backward60003 v2及更新主线的2352是独立后继，必须自身构建和验收。AD／out／sparse／加速器等未实现范围不计入本批。默认800函数／15单元、完整合同0／2590、0／688、0／17及原H／64866 UNKNOWN状态保持。

## 公开记录中的临时下载地址

原官方运输审阅的公开副本仅替换三处临时签名下载URL，详见[逐项边界](official60002/public-copy-note.json)。公开副本不冒称与私有原运输审阅字节相同；原实际读取器仍保留原输入摘要作为历史运行身份。完整ZIP、原数值观察、所有源码与比较结果均未改变。
