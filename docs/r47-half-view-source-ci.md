# 半精度源视图的独立重建与 CI 入口

本增量提供可在新 checkout 中执行的源视图组装入口及五阶段 CI。它面向原 318 项比较中仍在源视图阶段失败的 32 项，保留原 half18 的完整输入集合、原比较器和所有资源上限。当前交付的是完整实现与验证入口，实际 Python/HIA 源码执行和后续原生资格仍待新运行记录。

## 已实现的源码路径

[便携入口](../tools/current_runtime/half_view_portable_static_r47_v1/README.md)接收精确 half18 assembly，逐文件核对 82 源码与两套 14 文件客户端，并为原绝对输入提供 114 个明确映射。原 41179 字节 SOURCE_INDEX、原请求和原源码胶囊保留。原组装控制器只有读取路径与请求入口两处适配；全部原文与逆变换保留。

low-scatter 使用已发布的 F64/half 联合根谓词，保留 F64 自根语义。11 个完整函数与两个 helper 经原组装器组合，随后进行共享谓词和同 block 的 u64 常量复用。原 62 core＋2 SUPPORT 检查及十四项容量/接口上限继续执行。该流程的父像严格是 half18；CDE822e 不能直接作为它的前像。

## 五个独立进程

[CI 代码](../tools/ci/half_view_source_static_r47_v1/README.md)从完整 checkout 依次执行下表。每阶段先核对已发布原预算，再创建 systemd 服务；实际进程检查 cgroup-v2 memory.max、RuntimeMaxUSec、UID/GID、工作目录、优先级和 CPU 配额后才执行命令。

| 阶段 | 精确输出 | 原时间上限 | 原内存上限 |
| --- | --- | ---: | ---: |
| 380a | parent380a/candidate | 300 秒 | 2 GiB |
| half15 | half15/candidate/assembly | 120 秒 | 1 GiB |
| half17 | half17/assembly | 300 秒 | 2 GiB |
| half18 | half18/assembly | 300 秒 | 2 GiB |
| view32 | view32/PORTABLE_REPORT.json | 180 秒 | 2 GiB |

父级源物化器安装的审计 hook 保持在各自进程内。每阶段保存完整 argv、stdin 声明、请求、实际资源观察、stdout/stderr 和退出记录。缺件、预算观察不一致或非零退出都会使流程失败。

[工作流](../.github/workflows/half-view-source-static-r47.yml)按所列代码路径的 push/PR 或手动 dispatch 触发，完整 checkout 并始终上传整个输出目录，包含隐藏文件、失败和部分输出。35 分钟 job 上限为 checkout 与上传留出空间，不改变任一阶段原上限。没有定时触发。

## 已完成的交叉审阅与实际边界

17 文件、186514 字节均已 Git 全文回读，根代理独立核对全部 SHA256/Git blob 身份、两个 namespace 树、四份便携入口改动的完整前后像、package manifests 和锁文件。另一个代理独立核对五个实际 CLI 的参数、相邻 assembly 路径、终态报告名称、原预算和上传路径。root 也检查了原/新完整函数的局部 SSA、分支及返回类型；这些检查不替代原 HIA 解析器。

此发布时没有新的 Python/HIA、cold65、native318 执行结果。工作流成功时只建立此次源静态重建；完整原 318、Owner/wire、冷构建、完整 SOURCE 和全 PyTorch 资格仍需各自原始执行记录。历史镜像上的匹配计数不转移给新源码，默认 development profile 保持原有身份。
