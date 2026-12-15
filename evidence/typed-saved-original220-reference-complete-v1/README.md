# 原始 SavedOriginal220 官方16例：完整归档与读取器

固定原运行49506904238／job152411263479／attempt1／commit03dcee513d4df3c6f1cbce1e39927470ed59c38c，原终态SUCCESS。本批次是独立PyTorch原始观察与只读证据，不计HIA原生比较通过。

## 实际核验

原compact16864842354完整ZIP为3079431字节，SHA-256 `0b5fe4d717a2eeb6ccd23d2c7d67309d96ea496d5dffd4964f07c7d7069ecd68`。六完整base64片与assembler恢复相同ZIP。三个ZIP成员、124个TAR成员、94个正规正文20407159字节全读；25目录与5符号链接仅核原metadata，未跟随或创建链接。

三个原reader源码逐字不变，原只读adapter558eb0实际exit0。32份原输入字节相同，整个summary/proof/observations除明确的新物理metadata外相同。原/tmp空间不足写入失败、未启动执行、输出移/dev/shm的完整正逆均保留，不重造历史inode或纳秒。

ROOT独立064952实际exit0：重读整ZIP/TAR和全部94正文，实际调用未改的原validate_observation。完整16例／304检查点／392×17快照／160×4关系／128 Saved事件／80 public unpack／32 Version不匹配RuntimeError均保留。16完整JSONL原行与原job日志和原重放stdout逐字相同。每例的public unpack Python/TensorImpl身份一致、Saved-only保留存储与最终weak释放均为实际原观察；不比较跨运行地址。

## 完整原件与重放

[master.json](master.json)固定来源和边界；[complete-review.json](complete-review.json)含15份完整UTF-8正文；[records](records/)提供独立文件。[original-api.json](original-api.json)、[original-job.log](original-job.log)、[original-execution-sdks.json](original-execution-sdks.json)保留原接口和执行记录。

用[zip-carrier/assemble.py](zip-carrier/assemble.py)读取part-00.txt至part-05.txt恢复原ZIP。records/verify_restore.py固定原恢复目录；更换目录须记录完整路径修改。records/replay_original_reader.py仅映射两个固定归档根到实际恢复文件，原reader正文不改。[root-check.py](root-check.py)为ROOT实际完整核验源码，[root-complete-read.json](root-complete-read.json)保留全部正文身份和完整错误，[root-review.json](root-review.json)记录原行、当前reader绑定、adapter正逆及原SDK。

[independent2115-peer.json](independent2115-peer.json)是此前2115原16集成的静态独立审阅：28全文体、11生产源、完整比较器和原参考接口；ROOT重新计算其全部静态证据相同，不代替产品执行或声称工作流全量人工审阅。

## 保持开放

909608695字节primary仅原元数据，未下载；私有12567安装正文未本地读取。本批次不重跑Torch/HIA，不执行backward，不宣称完整SavedVariable兼容。2115同次SOURCE＋双冷构建＋native/pure/reference比较须自身实际完成。默认800／15、完整合同0／2590、0／688、0／17保持。
