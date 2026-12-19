# 实际原始诊断接收

run50412297854 attempt2/job155576342134 已成功。严格 host V4 核对固定31份源码、完整官方 run/jobs/artifacts、完整日志、压缩边界和校验和后，收到完整 native22、retained 诊断及完整分片索引。原应用失败仍保留。

旧 native22 诊断的首处14字段差异：case5 `f32-two-inner-nodes-share-required-leaf`，observation7 `first-gradient:a`，HIA version=1，Torch version=0，数值、存储及布局相同。这是固定诊断比较顺序的结果，不是根节点重新执行完整原资格判定。

旧 retained：wrong-seed 的6绑定均不变；after-freed-ordinary57 的 a/b/c/m/y 不变，third 梯度从 [0.5,-0.25,0.75,-1] 变成 [1,-0.5,1.5,-2]，tensor/storage identity 更换而 version 仍为0。旧原生路径保持完整 Owner 不变，所以原始六绑定全不变谓词失败。

诊断接收成功只证明收到完整诊断和索引。84份原始文件/595分片/9窗口共557,208,613原始字节尚待根节点完整窗口接收；未把诊断接收计作应用通过，未重跑 Torch、编译器或原资格程序。后续修复在当前HIA完整源码上独立验证。整体PyTorch重写仍未完成。
