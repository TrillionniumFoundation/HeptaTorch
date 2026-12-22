# Scalar 独立基线的实际原生运行核查

## 结论与范围

GitHub Actions run **50994079693**、job **157431982555** 在 commit `e678a116986783be09f81fadb8bd09ea65003665` 上实际完成且成功。执行工作流为 `.github/workflows/hia-unified4005-f64-mse-scalar-broadcast-native.yml`，执行入口为 `main3908_unified_f64_mse_scalar_broadcast_native_v1`。

本次成功覆盖这个独立 scalar 基线的低层 native gate。当前 view44 runtime、R8 audit 修复、新增 R8 配置 binder controls，以及完整 PyTorch 兼容性均不在本次通过范围内。工作流名字中的 scalar broadcast 也不能代替其尚需单独执行的 MSE 标量广播应用数值验证。

实际运行：[run 50994079693](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50994079693)。

## 实际终端与运行元数据共同确认

- 17 个 reporting SOURCE controls、25 个原始 activation controls、32 个 consumer SOURCE checks 通过。
- 完整 SOURCE admission 及相同 source 的 prepare/admission 通过，随后才进入编译。
- bootstrap、session、runtime 三个 fresh 工具链阶段通过。
- unit49 的实际编译与完整监督检查通过；编译输出 ELF 为 **476,624 B**，SHA-256 为 `22fb8556b5dd75c4d6a97bd6b72912a011f285d44c0773e9142abf4f2318972a`，该编译 stderr 的完整长度为 0。
- 两次 cold build 产生同一映像：**14,848,000 B**，SHA-256 为 `f37c99f35bcf89b0bb530902a2e0bac3bff96a4d0f5ebebe7e59c061d9f1a363`。
- 两个 cold side 各执行 55 个 native cases，合计 110 个 application sessions；17 个 owned-entry processes 通过。
- 固定参考的 41 个共享 cases 与两个 native side 分别比较，合计 82 个精确比较，通过最终 `PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY`。
- 两个完整参考环境实际导入固定 Torch `2.15.0+cpu`，git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`，各有 11 个 wheels。

Job 元数据列出的 18 个步骤中，17 个成功；唯一 skipped 是成功路径无需执行的失败诊断步骤 14。不存在被跳过的 SOURCE、工具链、cold build 或 native/reference gate 步骤。

## 实际 SOURCE 与数值覆盖

实际 source 为 **13,271,231 B**，SHA-256 为 `2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e`。完整 SOURCE contract 为 `e5677da5c4abe9898a10f1e7f991efa25e0a5744`；native template 为 `8d84d5349480b27fe3309d23fc2d3202db459cdc`。

固定 SOURCE 描述包含 4,005 个 core functions、64 个 objects、45,141 个 main calls 和 32,455 个 external calls。资格 probe 的相应调用数为 45,149 / 32,462。编译了该完整源码映像，不表示逐一完成所有 4,005 个函数的数值覆盖。

55 个实际 gate cases 来自固定完整 cases 文件：50 个 state-copy cases（36 个成功与 14 个仅 native 的协议拒绝），再加 5 个 AD lifetime cases。它们包括 raw-word 拷贝、不同 rank、非连续/转置/offset 布局、alias、Version、跟踪叶节点、Saved 版本失效与梯度持有期。完整 case ID 及声明期望保存在 `complete-terminal-analysis.json` 的 `declared_case_catalog`。

实际参考 join 逐项比较 shape、strides、numel、offset、requires_grad、physical_hex，并核对 Version 增量、storage/Version/Tensor handle 保持及全部已命名 alias。固定期望依据为 literal raw words 和独立有限字节地址枚举，不涉及新的浮点计算模型。

终端提供完整通过状态、总体数目与映像身份，没有逐 case 的完整 native/reference 数值报告正文。因此这里未将声明的期望数值当作已经下载并逐项检查的观测数据。

## 完整证据与复放

原始 job terminal 只获取一次，未经截断或整理，完整保存为 `complete-terminal.log`：

- 152,718 B，1,860 个 split 后行条目；
- Git blob `d77facc88384d5064f766f124d9be9facd5ad479`；
- SHA-256 `033988c8a408c49e39087cd57b6ab8c6c19c22f60496b262305a36de31606624`。

`parse-complete-terminal.js` 只从显式分析副本移除 GitHub 时间戳前缀，并排除 command echo groups。全部 28 个有效 JSON 观测都保留原始行范围、完整原始日志文字和完整解析值。源码依据来自实际 head 的完整 Git 树路径，并核验每个完整 blob 的 bytes、Git identity 和 SHA-256。

`fixed-analysis-input.json` 固定全部输入；解析进行 127 项完整性和范围核对。第二次将输入 role 插入顺序反转后复放，整个 **84,154 B** 分析结果逐字一致。调用方式为 `createScalarTerminalEvidenceParser(U).run(input, readWhole)`；U 提供完整 identity，readWhole 按固定 pin 返回完整 UTF-8 原文。解析本身不执行 HIA、CPython 或 Torch。

## 原始运行产物

原始 artifact **17521925883** 为 **6,034,499,729 B**，ZIP SHA-256 为 `7f03c68f32a2ea73824c571bb7565591f0db904cb29cbc1a160f31164f353c68`，终端上传结果与独立 artifact API 元数据一致。

[原始完整 artifact](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50994079693/artifacts/17521925883)。

本次保存了完整 terminal 和完整 artifact 元数据，未下载或重新执行这个约 6 GB 的 ZIP 内部产物。本记录不向其他 runtime 或后继修复转移资格。
