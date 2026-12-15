# select_backward60003原官方比较失败

原[run49601898345](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49601898345)绑定head c857c971945ffac0905973e532a904eb1431fcd3、job152747199286。官方安装、私有环境、144生命周期捕获、来源复核和原件读取通过；严格比较及最终守卫失败，完整/compact/terminal三个artifact上传成功。

[完整原比较](original-reference-comparison.json)为1,679,079字节/SHA256 fd52e56d0618f0f392156112c62b3944dcc2f7af51a2b26066cb6721e65d8538；[完整原job日志](original-job.log)为112,291字节。[原API和失败定位](run-and-failure.json)完整保留。

72配方×两种释放顺序、1152快照/19584字段和1128共享公开参数错误均已比较。504差异全部为output.version：288条native1/reference0，216条native2/reference1，全部144生命周期受影响。无Version例外、无字节/身份归一。其他字段和公开错误比较未列出差异，但整体仍是FAIL_STRICT_REFERENCE_COMPARISON，不计官方通过。

正在修复HIA的functional返回额外增加一次Version，并验证slice60004是否同样受影响。原HIA、ELF、数据和比较器保持；后继候选必须产生自己的构建、原生记录及独立严格比较，后继结果不覆盖旧失败。
