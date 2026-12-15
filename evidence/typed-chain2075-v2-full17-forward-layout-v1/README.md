# 2075 V2：完整17字段回查保留119处前向布局差异

这是对已执行原44原生记录和原202提交实际30场景官方参考的只读复算。26支持场景、500共同检查点、1766快照、30022字段以及2920组别名关系全部参与；四个域外观察和14个原生控制保留。结果为119处差异，全部位于前向sum：99项strides、20项contiguous。

`inputs/`含完整原native44归档的精确base64、完整观察JSONL与23文件参考包。归档内1082个原成员的48665730字节逐一核对，12567官方安装文件的历史正文不在紧凑参考包中，因此不冒称本地重做完整安装custody。

`compare_full17.py`保留首次方向接口失败，`compare_full17_v2.py`只统一左右角色表示，并对same_tensor、same_storage、left_version、right_version四值完整比较。完整变化及逆像在`checker-whole-inverse.json`；产品原源码、原26门及原30配方保持。`result-v2/`为原失败正文，`root-replay.json`记录ROOT以未改动脚本独立复算，实际exit1，32595字节report和31935字节differences均逐字相同。零Version、梯度字节或别名差异仅限此次观察，119处布局失败没有改计。

复现：`python3.12 -I -S -B compare_full17_v2.py --inputs inputs --output NEW_OUTPUT`，预期exit1并完整报告119处差异；不启动候选或PyTorch。`local-master.json`和`complete-review.json`保留形成时的API403历史状态，本批实际Git创建和ROOT核验另由发布清单及root-replay绑定。

原参考运行是49457128471／artifact16841890104，不能替换第一次30参考49445420012的身份。此前可见12字段零差异不构成完整17字段通过。后继HIA加法布局实现必须以自己的源码、新映像和完整运行关闭此失败；默认应用及完整合同计数保持。
