#!/usr/bin/env python3
"""Execute every fixed actual1908 retained-gradient comparison on the new HIA image."""
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("retained2478_exact_native_derivation",HERE/"derive.py")
derived=importlib.util.module_from_spec(spec);spec.loader.exec_module(derived)
source,DERIVATION=derived.derive()
scope={"__name__":"retained2478_native_gate","__file__":str(Path(__file__).resolve())}
exec(compile(source,str(HERE/"derived-native.py"),"exec"),scope)
for name,value in scope.items():
 if not name.startswith("__"):globals()[name]=value
if __name__=="__main__":main()
