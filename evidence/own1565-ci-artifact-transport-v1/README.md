# 原 CI artifact 有界只读运输

工作流仅由其自身文件的branch push触发。它使用actions:read权限，固定读取原run49317312621与artifact16767308444，核对469824字节和SHA256 `9289b8bf0640d06fc95b9f0f3cff46c609376ea1999e00adb43dfbfba12573b9` 后，以8192字节分块写入原日志。无checkout、bootstrap、产品SOURCE、编译或原生运行。

[完整审阅](complete-review.json) 保留整个控制器与工作流；[ROOT审阅](root-review.json) 验证内嵌控制器逐字一致、固定身份、认证仅用于api.github.com原GET、重定向不携带认证与资源边界。原signed URL和token不写日志。运输运行结果与完整ZIP成员核验在实际返回后另行记录。
