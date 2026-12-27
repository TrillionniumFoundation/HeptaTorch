# 保留梯度与退休父节点的新 CI 验证

H 执行通道断连后，本工作流从已发布固定源码恢复 822e，在同一新候选上组合保留梯度 header 和退休源视图父节点修复，使用已发布统一客户端执行原 64＋1 冷构建及全部十二组验证。[控制代码与说明](../tools/ci/retained_cast_lifetime_r47_v1/README.md)保存完整请求、预算、三套控制器正逆和固定输入。

触发入口为[工作流](../.github/workflows/retained-cast-native-r47.yml)。仅 main 上所列代码路径的 push 或手动 dispatch 触发，无定时任务；使用独立并发组。首次提交后的实际状态以 Actions run/job 记录为准。

## 完整输入和实际预算

全部恢复程序分进程运行，保持源码审计钩子与后续编译隔离。恢复的原 builder 为 18797 字节，编译器／链接器为固定原二进制，保留全部 64 单元和十四项限制。

每阶段执行前读取真实 cgroup v2 的 memory.max、systemd RuntimeMax、MemoryMax、Nice、CPUQuota 和 ControlGroup；条件不满足即失败。冷构建上限 600 秒／4 GiB；十二组整阶段 3900 秒／4 GiB，各原脚本 300 秒，boundaries 为 120 秒，原 RLIMIT_AS 为 4 GiB。地址空间限制与 cgroup MemoryMax 分别记录。

每个客户端执行 cast272、rankn280、contract4、review48、int64 1260、boundaries31，两套共 **public1208 和 int642582**。六个原测试体、比较和人口逐字固定。单组失败或结果损坏被记录，余组继续尝试，最后保留失败；全局源码绑定失败则不启动原生测试。

## 输出与资格

成功要求完整冷构建、十二组全过和完整记录收集。收集器全文核对所有已索引原产物与输入，解码完整 wire，保留失败并无损归档全部原始资格文件，逐个解码回查哈希。工作流始终上传整个输出目录，包括部分失败，保留 14 天。

根代理已全文回读全部 **11 个文件／151112 字节**，重算三套控制正反变换，并确认 QUALIFY 的所有原断言保留。新 Python／HIA／原生的实际结果尚待首次 CI；代码审阅不能写成运行通过。

新记录绑定 Actions run ID、attempt、commit 和真实 cgroup，不冒充旧 ai395 六件。旧 822e build 正文缺失，因此不声明旧对象逐个对照；原收集任务与 24 个原始缺件继续单独恢复。默认 profile、完整 SOURCE 和全 PyTorch 资格保持开放。

## 首次工作流解析修正

提交 `c709084` 的原 [run 52124822037](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52124822037) 失败且 jobs 为零。job 级 `env` 使用了不可用的 `runner.temp` 上下文；已将输出环境变量移到执行 step，在上传 step 使用相同目录表达式，并同步固定输入身份。GitHub 的[上下文可用位置](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts)限定了这一区别。

完整 source、cold、qualify、collect 控制代码及全部预算保留。首次失败记录保留；修正后的实际运行仍需 Actions 原始记录确认。
