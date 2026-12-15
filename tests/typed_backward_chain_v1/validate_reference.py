#!/usr/bin/env python3
"""Rebind full private148 custody and independently check every IEEE/reference predicate."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import support,reference_binding
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--reference",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete148 reference reader")
r=reference_binding.bind(a.reference);support.dump(a.output,r)
print(json.dumps(dict(status="PASS_FULL_PRIVATE148_REFERENCE_AND_INTEGER_MODEL",counts=r["counts"],native_executed=False),sort_keys=True))
