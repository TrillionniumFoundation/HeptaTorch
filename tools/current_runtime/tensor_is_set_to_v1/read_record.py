#!/usr/bin/env python3
"""Pure physical readback only: no mode flag can select an actual child."""
from pathlib import Path
import argparse,hashlib,json,sys
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 raw=(HERE/"input-contract.json").read_bytes()
 if sha(raw)!=a.contract_sha256:raise AssertionError("complete pure contract")
 contract=json.loads(raw)
 if sha(Path(__file__).read_bytes())!=contract["reader_sha256"]:raise AssertionError("complete pure reader")
 source=(HERE/"qualify.py").read_bytes()
 if sha(source)!=contract["qualifier_sha256"]:raise AssertionError("complete producer/pure common code")
 m=type(sys)("is_set_to_pure_only");m.__file__=str(HERE/"qualify.py");sys.modules[m.__name__]=m
 exec(compile(source,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 a.mode="replay";m.main(a)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--record",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--contract-sha256",required=True)
 for name in ("actual-terminal-sha256","actual-output-sha256","actual-job-id"):p.add_argument("--"+name,required=True)
 main(p.parse_args())
