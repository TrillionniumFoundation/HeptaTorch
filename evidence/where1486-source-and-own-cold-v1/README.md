# HIA where 1486: complete source and own cold build

本增量发布完整74件来源（73份源码及合同），合计2,535,694字节，以及原始SOURCE 13330、独立冷构建136a4和对应根核对记录。

## 实际完成

- 候选来源4868484字节，SHA256 `d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a`，1,486个HIA函数。
- 原SOURCE `1a26f17283f-10ced-13330` 成功，完整120339字节stdout与空stderr；426项来源证明输入、73本地源码加合同、28个分区单元，以及原来源控制记录全部保留。
- 原独立冷构建 `1a26f46a7f4-10ced-136a4` 成功，893字节stdout与空stderr。28个全新对象、29个编译/链接进程、34个构建输入和460个完整监测输入已核对。
- 新ELF为6242304字节，SHA256 `0a1700ee40498fb81cb759922f43f82df4012349aea5bf2a598cb87d942e46b5`；build.json SHA256 `c52b67d48819b93366097cf5b109cff22561a7a31c33081c806d6697e8528efe`。栈路径174528字节，加4096字节预留，共178624字节。
- 构建创建的对象、runtime、manifest和link请求实际权限0600，工具快照及ELF0500；完整原SDK按观察值记录。原link.stdout被构建器重命名为最终ELF，原路径不存在记录保留。

## 范围

本增量仅确认来源和本候选的真实冷构建。48个独立固定参考案例已有单独证据，当前新ELF的张量行为比较尚待执行；不从参考或父映像转移原生运行资格。源码控制不等同于语义变异击杀，完整四份大型控制原件的身份另见SOURCE报告及根核对。

完整PyTorch的2590声明、688导数和17系统合同闭合数仍为0。默认800运行时没有切换。过去SOURCE失败、根读取器的初始模式假设错误和传输失败保留在原始记录。

## 入口

- 完整生产来源：`tools/current_runtime/tensor_where_source_v1/`
- SOURCE合同、原始H、报告、完整来源证明及输入清单：本目录`SOURCE/`
- 原始构建元数据、完整源码控制器/配置及输入清单：本目录`cold/`与`controllers/`
- 根核对：`root-SOURCE-review.json`、`root-cold-review.json`
- 冷构建原始SDK与物理读取：`complete-cold-actual.json`
