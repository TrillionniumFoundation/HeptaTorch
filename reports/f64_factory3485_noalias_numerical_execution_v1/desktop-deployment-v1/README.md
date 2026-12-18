# Actual deployment of the unchanged original numerical execution consumer

Source commit `bbe08e31742a49c79b0dae2014fd8b4f57268a4d` was completely
read back from GitHub before deployment. Actual desktop job
`1a28a4d6866-774e-6044` exited zero with all 639 stdout bytes, zero stderr,
both EOFs and no truncation or timeout. It copied all 11 files / 90,142 bytes
using the unchanged fully pinned original component deployer.

The entire 17,185-byte deployment report has SHA256
`2750e2ac8e05b98ec3980cdeb3088d15db3ddb2030080136de744f02f9b99e04`.
All original physical integers are preserved in the raw report and complete
transport records. Every source member, mode and Git blob was verified by the
actual deployment program and read again after copying.

The deployed package is at
`/tmp/heptatorch-noalias-numerical-execution-desktop-c10d-v1/repository/tools/current_runtime/f64_factory3485_noalias_numerical_execution_v1`.
Its explicit executable consumer lock SHA256 is
`8b94b1b8f39eb15d8cf005a2158c475d01d4c7f0e3529b6d5d8353660839d478`.

The first status read hit its original SSH deadline. That observation is
retained as `terminal-tool.json`; the same original job subsequently returned
the actual terminal record in `terminal-success-tool.json`. No second job was
launched. This deployment executed no HIA, Torch or numerical coordinator and
grants no numerical qualification.
