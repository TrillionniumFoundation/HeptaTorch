# Overlap VJP1565 首次真实文件入口 SOURCE 失败

原job `1a27522e044-10ced-19c10` 实际唯一启动并退出1，完整stdout/stderr为0/1550字节。原FIRST、六字段H、失败实体与所有原读取错误保留；[ROOT完整H核验](root-H-closure.json) 只闭合这个失败事实。

完整HIA正文5119719字节、SHA256 `a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661` 的tensor计算入口依赖闭包为92个已定义函数，command入口为141个，二者均有round_bf16和round_f16两个外部函数。49个差异为解析、Owner事务与输出路径。所有9个overlap入口的委托闭包为1312个已定义函数和3个外部函数。原project错误地把command的141断言用于tensor入口，在SOURCE构造阶段失败。

修复必须分别核验92和141的完整集合、函数体身份及1312/3委托边界；不能仅修改计数后授予通过。新Q/O、请求与完整逆变换另行审阅。本次没有获得SOURCE、cold、native或完整PyTorch声明资格。

原1987d已获得正向future fence，但历史执行仍UNKNOWN、quiescence未确认。其第一次retire UNKNOWN原件和后续同身份正向响应完整保留，不重放原请求。
