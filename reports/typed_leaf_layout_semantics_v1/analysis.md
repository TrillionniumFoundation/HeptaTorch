# 叶张量布局：固定 PyTorch 源码与最小数学案例

## 范围与证据身份

本报告只分析 PyTorch 固定提交 `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` 的普通 CPU strided 叶张量。8 个官方源码文件已从该提交读取，完整原字节的 Git blob SHA1 全部匹配，记录于 `source-admission.json`。

没有执行 Torch、HIA ELF、反汇编或新的远程任务。`derived-cases.json` 是纯整数地址与求和推导，不是数值运行的 PASS 证据。`derive_cases.py` 不导入 Torch；它枚举下列有限几何，核对叶地址唯一性、所有 view 地址属于叶的可见地址集，以及明确列出的梯度。

## 1. 必须区分的两个布局

在 `.grad` 初始为 `None`、`create_graph=False`、梯度布局约束默认开启、没有用户预置 grad/修改布局/特殊 hook 的普通 CPU 路径上：

| 叶的实际布局 | 首次累积后的 `.grad` 布局 |
|---|---|
| 非重叠且稠密，包括一般 transpose/permute | 非 singleton 维的 strides 与叶相同 |
| 非重叠但有 holes | row-major contiguous |
| `numel == 0` 的空叶 | 被视为 contiguous，继而 non-overlapping-and-dense；本报告没有 singleton 的两个空案例保留全部原 strides |

原代码会在 incoming grad 已符合布局且可被接管时直接保存它；否则按上述规则复制。后续普通一阶累积使用原 `.grad` 上的原位加法，因此保持已有 grad 布局。若 `.grad` 被用户预置为不同布局，或启用高阶梯度，上述“首次默认布局”不能直接当成每次都强制重排的契约。大小为 1 的维也有特殊规则：检查只要求 incoming grad 对该维的 stride 非零，不要求与叶逐字相等。因此本报告的六个叶形状都避开 singleton 维。

依据：[AccumulateGrad](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/functions/accumulate_grad.h#L69)、[layout contract 与 clone_obey_contract](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/utils/grad_layout_contract.h#L11)、[默认 enforcement 开启](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/AutogradState.h#L88)。

`as_strided_backward` 的直接返回值与叶 `.grad` 是两个层次。前者将 view 梯度散射到一个临时 storage，再按输入原 shape/strides 返回视图；随后叶 AccumulateGrad 才可能把带 holes 的输入梯度复制成 contiguous。因此不能把 raw VJP 的 strides 当成最终 `.grad` 的要求，也不能把最终 `.grad` 的 contiguous 布局倒推为输入 leaf 的地址布局。

依据：[as_strided_backward](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/FunctionsManual.cpp#L3470)。

## 2. 正确的地址到逻辑索引关系

以下 offset 和 stride 全部以 dtype 元素为单位；Half/BF16 的字节地址需再乘 2。

对叶 shape `b`、strides `beta`、storage offset `o_b`，逻辑索引 `i` 的地址是：

`P_b(i) = o_b + sum(i[d] * beta[d])`。

对 view shape `v`、strides `sigma`、storage offset `o_v`：

`P_v(j) = o_v + sum(j[d] * sigma[d])`。

本报告只选择叶地址映射单射、且所有 view 地址都在叶可见地址集内的情况。数学梯度为：

`G_b[i] = sum(seed[j] for j if P_v(j) == P_b(i))`。

这并不是将 `P_v(j)-o_b` 直接当作叶的 row-major 逻辑索引。正确实现可以先按真实地址散射，再按 `P_b(i)` gather 成逻辑梯度，最后按目标 grad strides 写入；也可以建立等价的地址到叶逻辑索引映射。以下闭式逆公式只针对给出的几何，不能推广成任意 positive strides 的通用逆算法。

固定 Torch 实际先按逆维顺序对 expanded zero-stride 维做 typed sum，并处理 singleton；非零 stride 的正重叠随后按索引累加。Half/BF16 一般不能把这些阶段改成任意顺序的扁平求和。本报告采用 1..6 的 seed，只有 9 和 12 两个非零结果，全部累积在两种 dtype 中精确可表示，故用于隔离布局错误，不用于证明一般浮点求和顺序。

临时 storage 的坐标使用 `shared_offset=min(o_b,o_v)`，然后分别减去此 shared offset。这里的非空案例均有 `o_v>=o_b`，所以 raw 输入梯度的 effective offset 为 0；最终 `.grad` 的 offset 也为 0。一般布局契约约束 strides，不对所有可能的 incoming grad 保证 offset 必然为 0。

## 3. 四个非空最小案例

各例都可由一个完整 backing storage 的 `as_strided(...).detach().requires_grad_(True)` 合法构成叶；不从其他叶的梯度链偷换输入。backing 用整数地址值填充即可，前后空隙可作为 canary。每个 view 的 seed 按逻辑顺序是 `1,2,3,4,5,6`；rank2 reshape 为 `(3,2)`，rank3 reshape 为 `(3,2,1)`。zero 维缩减得到 `[9,12]`。

| 案例 | 叶 shape / strides / offset | view shape / strides / offset | 叶可见 count / 相对 span / 最小完整 storage | `.grad` strides |
|---|---|---|---|---|
| Rank2 transpose-dense | `(2,3)` / `(1,2)` / `1` | `(3,2)` / `(0,2)` / `1` | `6 / 6 / 7` | `(1,2)` |
| Rank3 permute-dense | `(2,2,3)` / `(1,6,2)` / `2` | `(3,2,1)` / `(0,6,2)` / `3` | `12 / 12 / 14` | `(1,6,2)` |
| Rank2 holes | `(2,3)` / `(8,2)` / `1` | `(3,2)` / `(0,8)` / `3` | `6 / 13 / 14` | `(3,1)` |
| Rank3 holes | `(2,2,3)` / `(20,8,2)` / `1` | `(3,2,1)` / `(0,20,2)` / `3` | `12 / 33 / 34` | `(6,3,1)` |

“相对 span”是从叶 offset 起覆盖到最后可见元素所需的元素数，包含 holes；“最小完整 storage”另含叶前缀 offset。两者都不等同于逻辑 count。

### Rank2 transpose-dense

叶的逻辑行地址是 `[[1,3,5],[2,4,6]]`。令 `q=p-1`，当 `0<=q<6` 时，逆映射为 `(q%2, q//2)`。

view 反复读取地址 1 和 3，故叶 logical grad 是 `[[9,12,0],[0,0,0]]`。`.grad` 保留 `(1,2)`，其物理顺序必须是 `[9,0,12,0,0,0]`，不能把逻辑扁平数组原样复制到该物理布局。

独立 identity-clone 案例：给 `leaf.clone()` 的逻辑 seed `[[1,2,3],[4,5,6]]`，叶 logical grad 必须等于 seed，物理 grad 顺序为 `[1,4,2,5,3,6]`。

### Rank3 permute-dense

叶地址 `p=2+i0+6*i1+2*i2`。令 `q=p-2`，逆映射为 `(q%2, q//6, (q//2)%3)`，并保持各维范围检查。

view 读取地址 3 和 9，对应叶 `(1,0,0)` 与 `(1,1,0)`。logical grad 的 row-major 顺序为 `[0,0,0,0,0,0,9,0,0,12,0,0]`；物理 grad 为 `[0,9,0,0,0,0,0,12,0,0,0,0]`，strides 为 `(1,6,2)`。

### Rank2 positive-stride holes

叶逻辑行地址为 `[[1,3,5],[9,11,13]]`。令 `q=p-1`、`i0=q//8`、`r=q%8`、`i1=r//2`；只有 `i0<2`、`r%2==0`、`i1<3` 的地址可见，其他地址是 holes，不能分配给任何逻辑元素。

view 读取地址 3 和 11，对应叶 `(0,1)` 和 `(1,1)`。logical grad 为 `[[0,9,0],[0,12,0]]`；最终 contiguous grad 物理顺序为 `[0,9,0,0,12,0]`。

identity-clone 若逻辑 seed 为 `[[1,2,3],[4,5,6]]`，最终 grad strides 为 `(3,1)`，物理顺序为 `[1,2,3,4,5,6]`。复制原叶 `(8,2)` 但只分配 count=6 会访问相对最大偏移 12，超出该 allocation。

### Rank3 positive-stride holes

叶地址 `p=1+20*i0+8*i1+2*i2`。令 `q=p-1`，依次取 `i0=q//20`、`r=q%20`、`i1=r//8`、`i2=(r%8)//2`，同时检查各维上界和最后余数为 0。

view 读取地址 3 和 23，对应 `(0,0,1)` 和 `(1,0,1)`。logical 及 contiguous 物理 grad 均为 `[0,9,0,0,0,0,0,12,0,0,0,0]`，strides 为 `(6,3,1)`。原叶 count=12，但相对最后偏移为 32；保原 strides 而只分配 count 仍不安全。

四例在相同 seed 下执行普通一阶累积时，数学上依次得到 `G,2G,3G`，原 `.grad` strides 保持。具体运行时 Version 计数尚未实测，本报告不指定或伪造该值。

## 4. 两个 empty leaf 案例

| 叶 shape / strides / offset | view | 首次 `.grad` 预期 |
|---|---|---|
| `(0,3)` / `(7,2)` / `0` | 相同空几何 | shape `(0,3)`，strides `(7,2)`，numel=0，storage bytes=0 |
| `(2,0,3)` / `(20,8,2)` / `0` | 相同空几何 | shape `(2,0,3)`，strides `(20,8,2)`，numel=0，storage bytes=0 |

`Contiguity.h` 对 numel0 立即返回 contiguous；`TensorImpl` 的 non-overlapping-and-dense 计算首先接受 contiguous。因此这两个叶不能因看似有 holes 的 strides 被归入非稠密分支。`as_strided_backward` 检出零大小维后返回输入 shape 的 zeros；叶累积器再按契约复制为叶 strides。`empty_strided` 的 storage 大小计算遇任意零维返回 0，并不因为大 stride 分配伪造的数据 span。

empty 的逻辑索引集合与可见地址集合都是空集，不存在 storage offset 到逻辑 index 的可解项。所有 count/shape 分析都应在计算 `(size-1)*stride`、执行除法、读写数据或累加之前处理零维，避免 unsigned 下溢。空 grad 必须是已定义的 tensor；它与 `.grad is None`、尚未发生 backward 是不同状态。

依据：[numel0 contiguity](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/Contiguity.h#L14)、[TensorImpl dense short circuit](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/c10/core/TensorImpl.h#L2765)、[empty strided storage sizing](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/EmptyTensor.cpp#L85)。

## 5. 实现与后续数值门的最小分界

1. 先分别证明叶逻辑 count、叶 storage span、合法可见地址集。不能以“所有stride>0”代替无重叠，也不能把 count 当 span。
2. fresh leaf grad allocator 选择正确目标 strides：非空稠密置换保布局；holes 改 contiguous；empty 保持固定源码的 dense 分类。保留所有字节乘法、地址、容量及事务失败处理。
3. identity gradient 按逻辑坐标读 incoming seed，再按目标 grad strides 写，不能无条件逐物理位置 copy。
4. direct-view VJP 以叶实际 storage 几何映射到叶逻辑坐标；最终写入目标 grad 几何。保持现有 zero-axis typed reduction 和正重叠加法顺序。
5. 先各自验证 identity-clone 与 direct-view 两条路径，再验证重复 backward、held/retained、clear 与释放。只解除 contiguous validator 无法解决上述 allocator 与地址映射问题。

本报告并未证明所有正 stride 布局均可由简单除法逆转。对于任意合法 injective 布局，用完整逻辑坐标枚举形成地址映射或采用等价 gather，才不会把 holes 或交错维度误当作线性逻辑索引。超大 stride 导致的 storage span 与临时空间边界也应独立约束；小 count 不保证小 span。

## 6. 未运行的最小参考构造

下面只是供之后授权的参考收集器使用的构造方式，本次没有执行：

```python
# 对 derived-cases.json 中任一 case；dtype 取 float16 或 bfloat16。
backing = torch.arange(case["source_storage_minimum_elements"], dtype=dtype)
leaf = backing.as_strided(case["shape"], case["strides"], case["offset"])
leaf = leaf.detach().requires_grad_(True)
view = leaf.as_strided(case["view_shape"], case["view_strides"], case["view_offset"])
seed = torch.arange(1, view.numel() + 1, dtype=dtype).reshape(case["view_shape"])
view.backward(seed, retain_graph=True)
# 检查 leaf.grad 的逻辑值、shape、strides、storage offset；
# 对非空 leaf 的 backing 同时保留全部 prefix/hole/suffix canary。
```

不得将这段未运行示例或整数推导当成 Torch 参考实测、原生资格或完整重写完成证明。
