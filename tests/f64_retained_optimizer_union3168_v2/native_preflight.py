#!/usr/bin/env python3
"""Keep the entire previous source gate and reject its observed missing-global failure."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.numeric()
ORIGINAL=binding.ROOT/"tests/f64_retained_optimizer_union3168_v1/native_preflight.py"
_raw=binding.read(ORIGINAL,'1ac2d160f4d4d5b848f74909aa1068aa1b36ad07cf1c4672f8984590861816be')
_prior=dict(__name__="retained96_whole_previous_source_preflight",__file__=str(HERE/"native_preflight.py"))
exec(compile(_raw,str(ORIGINAL)+":complete-scope-successor","exec",dont_inherit=True,optimize=0),_prior)
dependency=binding.load(HERE/"dependency_admission.py","retained96_actual_execution_dependency_admission")
DERIVATION=dict(complete_previous_wrapper=binding.derive.pin(_raw),complete_previous_derivation=_prior["DERIVATION"],whole_previous_source_gate_unchanged=True)
def main():
 proof=dependency.check(binding,sys.modules["engine"])
 result=_prior["main"]()
 output=Path(sys.argv[sys.argv.index("--output")+1])
 binding.save(output/"execution-dependencies.json",proof)
 return result
if __name__=="__main__":main()
