# 三项原始 CI 的完成结果与完整 compact 审阅

三个原始作业均已完成 success。本目录保留完整原 API、作业日志、独立审阅的全部源代码与实际结果；没有重新派发原始作业。

| 原始入口 | 实际结果 | 对应范围 |
| --- | --- | --- |
| [corrected2364 select 严格对照](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49628711243) | 72 配方、144 生命周期、1,152 快照、19,584 原始字段、1,128 共同公开错误、432 对象关系；差异 0、Version 例外 0。 | 同一 corrected2364 原 native144 对完整原官方144；本次没有重启 native 或 PyTorch。旧 504 个 Version 差异的失败原件保留。 |
| [diagonal60005 独立 SOURCE 与 own43 冷构建](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49634023742) | 新物理根 SOURCE 及 43 新对象、44 工具过程、135 产物完成；ELF 9,023,488 B，SHA-256 `5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81`。 | 41 core 单元与 owners/rng 两个支持单元。新 ELF 与已留存桌面映像逐字相同；此作业只构建，没有执行产出映像或 PyTorch。 |
| [slice60004 首次直接官方对照](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49638264349) | 132 配方、264 生命周期、2,112 快照、35,904 原始字段、1,920 共同公开错误、792 对象关系；差异 0、Version 例外 0。20,712 数值元素逐位相同，最大误差 0。 | 新固定 PyTorch 官方264 与已留存 corrected2364 native264 比较；没有重启原 native。rank65 和 step×stride 域外观察分别单列，不计等价。 |

## 独立产物审阅

[完整 master](peer/actual-master.json)和[实际结果](peer/execution-v2/result.json)记录新只读检查会话 45274，exit 0。三个既有 ZIP 均完成整包 digest 与 CRC 核验，全部 compact TAR 的 454 个条目、392 个普通文件、90,827,214 字节及 18 个可用过程回执逐项读取；406 个本地输入共 133,344,826 字节在检查结束再次保持一致。

select 的原严格比较核心在全部144 native行、完整帧索引和144官方行上实际重新执行，仍为零差异。compact 没有完整 Owner 正文、ELF 与完整参考环境，因此本审阅没有重新执行全量 admission。

slice 的264官方行、2,112份原17字段快照、17,467行安装清单前后表逐项核验；原9,572字节 inventory reader 对两个完整表实际返回成功。compact不含原4033 native正文和751,277,549字节 wheel安装正文，本审阅没有重新执行全跨native比较或授予新的环境准入。原严格报告与成功过程链均完整绑定。

diagonal compact包含SOURCE/cold报告、外层过程及135产物身份；135二进制正文和44工具流不在compact，本审阅不声称重新运行原产物reader。完整 full artifact 的ID、大小与digest保留在原API和日志中，和已完整读取的compact分开记录。

首次本地审阅将43单元全部分类为core，断言失败。后继仅修正为41 core＋2支持，并核对完整135项集合；原失败、完整前后源码和单模块逆像均保留。产品、CI报告和判定阈值未改。

## 资格边界

这些成功只授予以上固定源码、映像、原过程与有限样本。新的 diagonal 官方作业、六dtype select_scatter、slice_scatter 与 combined2393 分别验收。默认入口仍为800函数／15单元；完整原生声明0／2590、导数0／688、完整系统0／17保持。
