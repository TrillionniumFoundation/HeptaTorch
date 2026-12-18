#!/usr/bin/env python3
"""Whole original native/pure numerical coordinator with explicit new56 population and3151 admission."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.install()
ORIGINAL=adapter.ORIGINAL/"run.py"
raw=binding.read(ORIGINAL,"7d3ca531d78d1d071de667ae1b1b8d2664346b972aac1ad6714c1f1fc4dbe5ca")
prior=dict(__name__="strided56_complete_original_run",__file__=str(ORIGINAL))
exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),prior)
previous=prior["scope"]["source"].encode()
binding.need(binding.derive.pin(previous)=={"bytes":6947,"sha256":"d6443dd5605a04d7e3331074df7f0cbab43822fac418d67180cfe21c575a6af8"},"entire original effective run")
edits=json.loads("[[\"Run or replay every fixed56 live SGD/Saved interaction without filtering.\",\"Run or replay all56 independently captured strided SGD cases without filtering.\",1],[\"PASS_56_NATIVE_F64_SGD_SAVED_INTERACTIONS\",\"PASS_56_NATIVE_F64_STRIDED_SGD_CASES\",3],[\"FAIL_56_NATIVE_F64_SGD_SAVED_INTERACTIONS_RETAINED\",\"FAIL_56_NATIVE_F64_STRIDED_SGD_CASES_RETAINED\",1],[\"FAIL_NATIVE_F64_SGD_SAVED_INTERACTION\",\"FAIL_NATIVE_F64_STRIDED_SGD_CASE\",1],[\"heptatorch.unified3131-sgd-saved.\",\"heptatorch.current3151-strided-sgd.\",1],[\"actual_backward_calls=0 if failures else 144\",\"actual_backward_calls=0 if failures else 168\",1],[\"actual_sgd_calls=0 if failures else 64,actual_zero_none_calls=0 if failures else 8,actual_zero_inplace_calls=0 if failures else 8\",\"actual_sgd_calls=0 if failures else 168,actual_zero_none_calls=0 if failures else 56,actual_zero_inplace_calls=0 if failures else 0\",1]]")
source,DERIVATION=binding.derive.apply(previous,edits,"whole run population-only inverse")
binding.need(binding.derive.pin(source.encode())=={"bytes":6932,"sha256":"a4e21baf99741947dd3eeae9e5db197e10bd335aa2faa4b04fe2ee7c7c4809fa"} and binding.read(ORIGINAL)==raw,"complete original run inverse")
scope=dict(__name__="strided56_complete_run",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(ORIGINAL)+":complete-new56-population","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":raise SystemExit(main())
