# 完整原 CI artifact 核验

原witness运行49317312621及只读运输49326013117均成功。完整469824字节ZIP、原8条运输SDK、全日志、全部61数据块及23成员现已独立ROOT核验，解压总字节2074596；完整32396字节验证结果逐字复现。

两份原报告与原witness日志逐字一致。before/after标准库清单均344622字节，完整1309行；底层标准库文件没有另行运输。编译器729088字节及链接器450560字节完整payload的固定SHA与Git内容哈希通过。完整ZIP以纯base64保存在本目录，供新独立CI从固定字节使用。

[ROOT闭合](root-complete-closure.json)、[全部实际原件索引](master.json)、[完整接收器及原失败](complete-reader-review.json)明确区分环境和工具链见证与产品SOURCE/cold/native资格。唯一接收器修正为JSON角色集合比较；原源码、失败及单编辑逆像保留，原CI未重跑。
