# 2073 双冷构建与完整产物回读

原运行 [49444718663](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49444718663)，job152202778669，attempt1，源码提交0c6f082dd24806ed340b8b5716f997bc52aa2f04，已实际成功。ROOT逐字接收全部原API和日志，并重跑原接收器；37,763字节结果与提交者完全相同。独立新读的原日志和全部job数据也相同。

正式parser和partition实际接受2,073函数、22,659块、88,990指令，38个单元与固定源码预测逐一一致。两次各编译38个新对象并link，共78个工具过程；完整120个产物逐字一致。新ELF为7,974,912字节，SHA256 d6d59384428b26864395ffec4bc3fb6c4ceaaf33277b4b76b150b3597580e1eb。

## 完整实物回读

ROOT成功取回artifact16834674974。完整37,019,683字节ZIP的SHA256为1098e8d8e07b80c5dd4d09ccbd055f2913dc1f8f5578cfb2876ea2acc6a70184；三个ZIP成员全部读取并检查CRC及外层SHA256SUMS。178,688,000字节内层tar的SHA256为cd3742c6c5a369eb5507c217ed2068931d789ea436de5139c5db48d39a34ef43。578个成员中511个普通文件全部按manifest校验原字节。符号链接只读取原目标元数据，不重新指向原CI路径。

原SOURCE报告、两份cold报告和所有工具过程收据均已取回。ROOT对整个原36单元读取器只应用原已固定的六项计数适配，完整逆回原文件后实际调用check函数。它读取两份独立本地副本的所有源、对象、输入流、输出流及链接包，重验78份工具过程收据，并逐字比较全部120个产物。相对原CI结果，只有两条明确的目录位置变为接收端路径，其余完整结果相同。

另重新绑定426条controller／builder输入记录、原pair报告未打印的426＋240条完整记录，以及5个受监督Python阶段的原收据和完整双流。原CI的inode和纳秒时间仍作为历史元数据保留，不伪装成接收端文件身份。

## 可复现内容

原九件接收文件和master均保留。agent-receiver-README.md记录最初仅接收API／日志时的边界；本页、root-review.json与full-transport-result.json记录随后完成的全包回读。verify-artifact-transport.py在同目录获得原artifact.zip和native-evidence.tar后可用python -I -S -B执行；完整manifest在artifact-manifest.json保存。

初版本地接收器把pair.json与stdout误认为完全相同，因两个未打印映射而拒绝。这是接收器假设错误。修正严格遵循原pair.py的输出投影，并逐项验证全部额外记录，没有放宽原构建比较或修改产品。

**此结果只证明2073源码的正式检查、可复现冷构建与完整产物回读。新ELF尚未在本项执行，Tensor／Torch／多视图梯度数值资格仍待独立运行。** 旧2044／061d结果不转授。默认800／15及完整合同0／2590、0／688、0／17不变。
