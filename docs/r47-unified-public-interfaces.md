# R47 统一默认 int64、图接口与 backward 错误处理

本次源码增量重建两套完整的十四文件客户端，将默认高维 int64 路径与当前 HIA 原生接口组合。数据运算继续通过原生协议执行。

## 代码与验证

保留默认高维 int64 二元运算及非默认 alpha 路径，并接入 canonical owned graph 查询与生命周期管理。ToCopyBackward0 只有一份类定义，同时保留 legacy 和 owned 两张类型表的 25 映射。保存轴元数据方法与当前 matching 方法逐字一致，保留 storage_offset=None 的 sentinel。

canonical 保留整数 requires-grad 与无梯度 backward 的错误处理，并接入与 matching 相同的高维 float64 显式种子诊断。错误分支读取实际原生元数据，先处理形状不匹配，再处理实数／复数 dtype 不匹配。

全部 28 个文件具有完整正向和逆向重建。整数补丁与图接口补丁按两种顺序组合后，全部文件相同。原独立图验证器的 63 个编码检查和新增 320 个错误控制检查全部通过。诊断表达式直接与 matching 实现核对。

源码组合任务 `1a2b7886e72-d253-3dac6`、原 3043 控制准备任务 `1a2b78b2e9b-d253-3daf6` 均完整退出 0。43 个公开包文件共 1,182,331 字节已逐 Git blob 全文回读；独立重算子树为 `dd01327f18fa158de7fe18b1f3c333982248fdeb`。

声明 CLI 实际任务 `1a2b7954108-d253-3dbe3` 在 120 秒／1 GiB、无标准输入条件下完整退出 0。首轮 CLI 的 JSON 解码后 tuple/list 表示比较失败及完整五件/API记录均保留；修正采用规范 JSON 的完整序列化比较，并保存前后控制器全文和逆变换。源码组合、原生调用、数值比较器和原测试人口未改变。

## 复现

```sh
python3 -I -S -B tools/current_runtime/unified_public_interfaces_r47_v1/materialize.py --output /tmp/heptatorch-unified-public-clients
```

该命令只依赖包内文件，重建 client14/、canonical_client14/，输出 COMPOSITION_FACT.json 和 MATERIALIZATION_REPORT.json，重放完整变换与原静态任务记录。它不运行编译器、原生运行时或 Torch。HIA 源码及 822e0ca3 原生镜像通过记录身份关联，在独立构建与资格链中验证。

## 开放验收

本包覆盖接口源码与静态检查，不替代原 3043、1208、2582 例的实际原生资格。默认入口的带梯度转换、保留图和重复梯度累积兼容性继续修复；默认 profile 保持原状。完整 SOURCE 与全 PyTorch 合同仍开放。

详见[发布索引](r47-unified-public-interfaces.json)及[实际声明 CLI](r47-unified-public-interfaces-cli.json)。
