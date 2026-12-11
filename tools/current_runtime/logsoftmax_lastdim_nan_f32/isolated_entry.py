"""Prove the original home tree is absent before the actual native qualification."""
import pathlib,runpy,sys
if not __debug__:raise RuntimeError("isolated entry refuses optimized Python")
if pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d").exists():raise RuntimeError("original source home is visible")
if not pathlib.Path("/workspace/HeptaTorch").is_dir():raise RuntimeError("explicit capsule workspace missing")
sys.argv=["/workspace/HeptaTorch/tools/current_runtime/logsoftmax_lastdim_nan_f32/qualify_native.py","--workspace","/workspace","--reference","/workspace/native-source-review-forward-union-reference-v1/report.json","--output","/output/native"]
runpy.run_path(sys.argv[0],run_name="__main__")
