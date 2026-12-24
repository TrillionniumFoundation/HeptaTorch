# Saved24 kind 20/21 源码语义复核

**结论：未发现两函数候选新增的确定语义缺陷；保留当前候选，不追加修改。**

本次完整读取 11 个固定 HIA 原始单元，共 4048458 字节。完整身份、28 个关键函数的零基 UTF-8 字节范围及切片身份列于 `semantic-review.json`。这些是源码审阅证据，不是 HIA 执行结果。

## 两处改动与实际构造对应

- `f64viewdag_binary_root_v1`：只增加 kind 20/21 的 alias 根路由。实际 normalization 构造为 `record(y, op, x, 0)`；输出拥有独立 F64 存储，左父为输入，右父为空。Softmin 由 kind 6 再接 kind 20。原几何、tracked/count、ordinary、dense、binding 和活体 history 顺序检查保留。
- `f64history_view_valid_v1`：只扩展合法父 kind 集合。私有子节点 header/epoch/live、父子相同 storage/version、正引用、严格 history 顺序、逐元素地址包含检查保留。

## 完整校验与递归边界

原 `f64norm_local_valid_r46_v1` 仍执行轴、形状、连续输出、输入输出独立存储及版本、saved token 和释放状态校验。alias-root 路由不代替这一完整门。无效 kind 20/21 也不能由旧 generic-binary 分支绕过完整 DAG 校验。

原 retained-child 扫描会调用 `permview_plain → relation → root`。当前新增 root 分支没有反调 `norm_local_valid`，没有增加递归调用边。原 DAG 容量、父序及无拓扑进展时拒绝的约束保持。

## 真实 F64 backward 分支

直接 normalization 根调用沿原 `f64ad_backward → f64binaryad_previous_f64ad_backward → f64clonejoin_previous_backward → f64ad_chain_check` 执行。kind 20/21 仍读取输出 saved token（字段 296）。计数不符时保存原 token 到 state 4016，再调用 `terror(6)`；已释放状态仍为 `terror(5)`。独立的内层 DAG saved-check 路径也保持同一规则。

## 资格范围

本审阅未修改源码、输入或 ref，未读取 Actions 日志或归档，未运行 HIA，也未宣称新两次冷构建或原 24 用例通过。已发布实际工作流仍须完成两次候选冷构建、原 24 比较、完整 Owner 检查和 wire replay。此次不重复原 metadata 190/363 审计，也不涉及 geometry 修改。
