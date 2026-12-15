# 主线2275＋Saved60001：2296函数源码、自身cold与首例兼容性失败

本批发布12份生产源、完整构造输入、一次独立42对象cold，以及随后原20测试的真实失败。父端点明确固定为main `7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88` 的weight_decay2275；不代表所有后续主线和并行包已合并。

## 实际HIA源码

[生产目录](../../tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/README.md)中的聚合为7169339字节／SHA256 `39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb`。2271父函数逐字不变，四个完整替换为command、saved_release、so_audit_records、optimizer_audit，新增21个saved_adleaf60001函数。16个独立Saved体逐字复用，五个适配当前main委托和审计结构。

ROOT独立核全部2275父体、32保护体、九个继承外部callee、完整正向重建及整聚合逆回。登记保留原五条并加入60001的完整router／response。操作仍限F32、leaf requires_grad、saved_original=True、rank0–4、最多262144元素；Hold192／magic3544385916372079688独立命名。60001本身不切换family，当前220/221、私有梯度和kind3保护体不变。

| 已实际完成的检查 | 结果 |
| --- | --- |
| 原固定main构造 | 16阶段／173输入 |
| 原Python parser／partition | 2296函数／24620块／99869指令／42单元 |
| 新改体typed SSA | 25函数／387块／1512指令／392call／538branch／0错误 |
| 完整路由检查 | 102源／52 AST／459历史路由体／27 authored路由；live302→305 |
| ROOT固定main路径绑定 | 216完整源1811418字节；另四构建源28606字节 |
| ROOT整逆 | 2271不变体、四替换、21新增、五Saved兼容逆、32保护体 |

上述原检查都有exit0终态，原失败和整逆分别保留。当前选定端点含225/226/227/229及新增60001。独立roll228登记仍保留，但不在父聚合内，不能因此算作已合并。原源码阶段null编译／运行字段保留原时间边界，实际cold另记如下。

## 自身42对象cold成功

原outer实际exit0，15.183091331004107秒，961字节stdout／0字节stderr，双EOF、无强清。42个对象均为新编译，再执行一次链接，原完整reader绑定132产物／43工具进程。

| 项目 | 精确结果 |
| --- | --- |
| 新ELF | 8765440字节 |
| ELF SHA256 | `fa18db015fe4d86abc330b6493ca85adb4b203d5cfa23f688ef3afa373cc8c62` |
| Compiler SHA256 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| 固定main image16 linker SHA256 | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |
| 原全部归档正文 | 213普通成员／70763569字节 |
| 原压缩归档 | 5376540字节／`c62b7cc4706ff370fa8586501a2fc62ddb866f9b11bcc4c3bbca8d529119f69f` |
| 完整运输 | 18实际Git片／7168720 base64字节 |
| ROOT独立完整读回 | session3867→ce0127，exit0；213成员／132产物／43原进程全部输入、stdout和stderr通过 |

ELF超过8MiB，实际使用独立固定main16MiB工具；旧独立60001的8MiB路径不变。16参数／三返回／32MiB输入／8MiB栈门保持，reader和监督器完整整逆保留。ROOT全文取回18远端片，再核本地原片、重组完整压缩包并逐成员核对，未重新编译或运行产品。

## 同映像原20单次失败

[原失败master](native20-original-failure/master.json)与[完整绑定源](native20-original-failure/source-review.json)保留真实执行。首例scalar-before-backward-saved-last中的foreign-219-2期望9，当前映像返回4；外层exit1、child正常exit0、无强清。此前该例Saved save/check/unpack已执行，后19例未运行。

完整69原件／1143675字节、原first和terminal、堆栈及60840字节压缩包保留。ROOT全文核五个叶及81121字节base64还原出的完整压缩包。原配方、17字段、四向关系、数值、Owner、Version和错误条件未改，原失败不算成功。

[固定main错误合同](native20-original-failure/fixed-main-error-contract.json)提供19个完整当前体与18个父体，ROOT逐字核对。219在该主线没有handler，沿原默认opcode返回4；220 action2/3/4属于实际tb220梯度路径，Saved kind5不能当Tensor kind1，源码推导精确返回1。后者仍需实际验证。后继须明确绑定这六帧的单一协议合同并保留原失败、全部Owner回滚和数值条件，不得通过接受错误码集合或删帧变为通过。

## 完整证据

- [source-master.json](source-master.json)、[source-review.json](source-review.json)：产品和原检查全量身份。
- [root-review.json](root-review.json)：源码、cold和首例失败的当前状态。
- [root-source-result.json](root-source-result.json)：完整父函数身份和两向整聚合逆。
- [root-frozen-source-inputs.json](root-frozen-source-inputs.json)、[root-fixed-main-binding.json](root-fixed-main-binding.json)：216正文和固定main直接树绑定。
- [parents/weight_decay2275.hepta](parents/weight_decay2275.hepta)：完整选定父聚合；独立60001仍使用既有生产源。
- [cold/master.json](cold/master.json)、[cold/execution-source-review.json](cold/execution-source-review.json)、[cold/original-sdks.json](cold/original-sdks.json)：自身cold工具及原进程。
- [cold/transport-index.json](cold/transport-index.json)、cold/archive-parts目录：完整213成员归档。
- [root-cold-archive-result.json](root-cold-archive-result.json)、[root-verify-cold-archive.py](root-verify-cold-archive.py)：ROOT实际完整读回。

ROOT首版检查器错误比较声明变量名／entry标签，已改为完整参数类型／返回类型／effects且保留全部函数体身份；两递归树缓存被拒后重新读取完整直接树。两项ROOT原失败与整逆均保存，没有改变HIA或原产品测试。此前无终态tmpfs作业保持未知。

第二cold、明确协议后继的全部native／pure／官方17字段以及family／220/221／kind3共存仍开放。旧独立2136和并行narrow_copy资格不转移。默认800函数／15单元、完整合同0/2590、0/688、0/17保持；完整PyTorch重写尚未完成，原UNKNOWN作业未重放。
