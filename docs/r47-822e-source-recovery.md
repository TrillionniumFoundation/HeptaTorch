# 822e HIA 源码与原始执行记录恢复包

本增量使四指令清理修复、完整前后函数、源变换及已取得的原执行记录在 Git 中可达。[56 文件恢复包](recovery/r47-CDE822e-source-and-original3918-v1/README.md)共 **1524860 字节**，全部 Git blob 已全文回读、核对 SHA-256 与 Git 身份，递归子树 `529682b65f9f6f24ab4abef849ea39c4efa93316` 已独立重算。

## 源码和实际冷构建

完整前后 `typedclone2711_previous_tensor_row_release` 函数与原变换保留。82 个源端点中只有 runtime、owner04 单元及 manifest 三个文件改变，其他 79 个源文件和两套 14 个客户端保持。原静态任务 `1a2b767c2fc-d253-3d83c` 与原冷构建任务 `1a2b77592c0-d253-3d905` 均完整退出 0；根代理重新核对其原请求、终态、见证、stdin、完整双流以及 API。

原 64＋1 冷构建生成 16769024 字节镜像，SHA-256 为 `822e0ca384990635b30bf2ee9ec1407cfaee7501c4ee24744f94c27eea2c9c35`。这些构建结果不自动扩展为新镜像的完整运行资格。

## 原 3918 的实际状态

19 个采集任务和 12 个比较任务共 **31 个原任务均退出 0**。完整 API 包为 946135 字节；根代理逐项检查 46 页 API、完整 HEX 字节和偏移、终态完整性与持久性，合计 stdout 279443 字节、stderr 0。

完整 Owner／wire 收集任务 `1a2b7bfc7ff-d253-3e16e` 已启动一次，但终态因 ai395 隧道断连尚未取回。原任务、原请求和控制器均已保存；**当前未宣告 822e 的完整 3918 资格**。此前 caaf 镜像的完整 3918 资格只属于其自身镜像。

## 原 3043 的缺件与源码逆变换

822e 的原 3043 为 **175 匹配、2868 未匹配**，全部观察与 CDE 父版本相同，原比较退出 1。严格收集中发现六个批次缺失共 24 个 native／replay 原始帧与响应文件，失败原样保留。包内恢复控制只允许从已有、哈希完全相同的原件复制；尚未执行，不将重新运行的输出冒充原件。

原完整 source82／client28 逆变换解码后为 33910742 字节，SHA-256 `59cf482c40534d43d8c1c08af33d152ce7d8c3e62a699267b1910c4d96b7fc52`。其大文件尚未取回。恢复包提供从已发布 CDE 父组装精确重建的脚本，写入前要求完整哈希一致；该脚本尚未在本包执行。

下一步是取回现有收集任务终态及原件，验证后无损归档所有原始文件；本次 Git 发布保留完整恢复入口和明确缺件。默认 profile、完整 SOURCE 与全 PyTorch 资格保持开放。机器记录见[本轮发布记录](r47-half-capacity-and-822e-recovery.json)。

## 新的完整源码恢复入口

[四文件恢复 CLI](../tools/current_runtime/recover_cde822e_source_r47_v1/README.md)已具体实现并全文审阅，20702 字节、子树 `d21860e666514cbe80ce25483e5decee2de4dc1e` 已独立核对。它在独立输出目录重建 `candidate/source82`、matching 和 canonical 两套客户端，保留原索引身份，重新核对原 33910742 字节全逆；同时执行原 T/V、三个负控、64 单元／14 上限、ABI、调用和 DAG 检查。

```sh
python3 -I -S -B tools/current_runtime/recover_cde822e_source_r47_v1/RECOVER_SOURCE82.py --repository /absolute/checkout --output /absolute/fresh-output
```

入口依赖固定 CDE211 包及其递归父包、已发布 56 文件 relay，另需原 F64 清理包的两个固定 donor。完整依赖及 SHA 在 README 中列出。编译器与链接器单独精确恢复，再执行新的 64＋1 冷构建。

脚本尚未执行，实际执行槽为空；源码审阅与 Git 字节核验不代替运行。后续 CI 将产生独立结果。原 3918 收件终态、24 个原始缺件及未取回的原冷构建全文继续保持开放。
