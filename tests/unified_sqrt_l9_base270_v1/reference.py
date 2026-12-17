#!/usr/bin/env python3
"""Check the complete independent reference installation in its own interpreter."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prefix",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    prefix=a.prefix.resolve()
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert Path(sys.executable).resolve()==prefix/"bin/python3.12"
    assert Path(sys.prefix).resolve()==Path(sys.base_prefix).resolve()==prefix
    assert all(not Path(x).exists() or Path(x).resolve().is_relative_to(prefix) for x in sys.path)
    source=ROOT/"tests/rankn_float_copysign_v1/reference_environment.py"
    raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
    spec=importlib.util.spec_from_file_location("original270_full_private_custody",source)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(source),"exec"),module.__dict__)
    alias_path=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-v1/wheel_alias4.py')
    alias_raw=alias_path.read_bytes()
    assert hashlib.sha256(alias_raw).hexdigest()=='871e3cb3471a23ed18a4d702abd14852d92e443b3cd8053bf8c989fe0243e047'
    alias_spec=importlib.util.spec_from_file_location('original270_exact_four_preserved_wheel_aliases',alias_path)
    alias=importlib.util.module_from_spec(alias_spec)
    exec(compile(alias_raw,str(alias_path),'exec',dont_inherit=True,optimize=0),alias.__dict__)
    report=alias.verify(prefix,prefix/'pytorch-reference-wheel.whl',a.manifest,source)
    assert report['all_single_link'] is False and report['all_other_private_files_single_link'] is True
    assert report['exact_preserved_wheel_aliases']['alias_count']==4
    assert report['exact_preserved_wheel_aliases']['historical_single_link_proof_transferred'] is False
    assert report["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
    assert report["wheel_members"]==12567 and report["complete_wheel_member_bytes_and_modes_verified"] is True
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
