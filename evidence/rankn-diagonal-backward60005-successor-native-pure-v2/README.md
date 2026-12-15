# diagonal_backward60005 自身原生264与完整重放264

本次原生执行和纯读重放均实际exit0。它们使用独立2379 HIA后继生成的9023488字节ELF，SHA256为5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81；没有移用corrected2364的结果。

| 项目 | 本次原始结果 |
| --- | --- |
| 配方／生命周期 | 132／264 |
| 帧／Owner观察 | 4788／7464 |
| 张量快照／原字段 | 2112／35904 |
| 原生完整档案 | 3478文件／26346942字节 |
| 重放完整档案 | 94文件／17679670字节 |
| 完整执行源码 | 两档均包含相同90体，39 Python AST |
| 重放原输入／原生记录 | 3472项原物理身份及字节／3385条记录 |
| 完整回滚字节比较 | 1870588224字节 |

[交付主清单](master.json)固定全部来源、原始job和28个发布原件。原生job为1a27b4736e5-10ced-1e66e，重放job为1a27b4a157c-10ced-1e695，两者终态均0、双流完整。全部90份实际执行源码在[execution-source](../../tools/current_runtime/rankn_diagonal_backward60005_successor_v2/finite-native-pure-v2/execution-source/)按原相对路径公开；support仅填入实际ELF及profile身份，监督器仅改名称与锁身份，完整正逆均成立。原cases/native_core/qualify/replay保持。

[ROOT完整审阅](root-review.json)和[ROOT实际过程](root-process.original.json)记录独立完整档案检查：3572成员全大小、SHA256、Git、模式读回，历史物理元数据保持原整数；检查输出与[原46334字节报告](complete-audit-result.json)逐字节相同。原两次SSH失败、首次AST次序断言失败和错误路径ENOENT保留在原回执中；没有改写为成功。

## 只读复核

以下命令只恢复已发布原始档案并读取内容，要求输出目录及结果文件均不存在：

```sh
python3 -I -S -B evidence/rankn-diagonal-backward60005-successor-native-pure-v2/assemble_received.py --inputs evidence/rankn-diagonal-backward60005-successor-native-pure-v2 --output /tmp/heptatorch_diagonal_originals_review
python3 -I -S -B evidence/rankn-diagonal-backward60005-successor-native-pure-v2/check_original_archives.py --directory /tmp/heptatorch_diagonal_originals_review --output /tmp/heptatorch_diagonal_originals_result.json
```

结果应与complete-audit-result.json完整字节相同。base64载体是实际Git全文可取的正文；不把二进制Git原始读取失败描述为成功。独立冷构建全部135产物的原reader及报告已绑定，完整cold二进制档案正在单独封存。

## 后续验收

当前PASS是有限原生模型和原始记录重放。直接官方diagonal比较尚待，output初始Version0尚未被官方实测核准；自动AD图集成、完整导数和完整PyTorch声明继续开放。默认800／15及完整0／2590、0／688、0／17保持。
