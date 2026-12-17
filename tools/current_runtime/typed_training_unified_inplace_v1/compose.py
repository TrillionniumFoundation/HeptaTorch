#!/usr/bin/env python3
"""Compose the complete unified3056 source with both immutable input programs."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":9757295,"sha256":"48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462"}
SOURCE={"bytes":9998305,"sha256":"7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397"}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular full source")
 b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"unchanged complete read")
 return b
def compose(parent,expected_parent_sha256,repository,base,canonical):
 need(__debug__ and expected_parent_sha256==PARENT["sha256"],"fixed complete2990 parent")
 raw=read(parent);need(pin(raw)==PARENT,"whole parent identity")
 lock_raw=read(HERE/"source-lock.json");lock=json.loads(lock_raw)
 need(lock["schema"]=="heptatorch.unified-inplace3056.source-lock.v1" and lock["parent"]==PARENT and lock["source"]==SOURCE,"fixed complete source lock")
 own={name:pin(read(HERE/name)) for name in lock["files"]}
 need(own==lock["files"],"all complete production sources")
 inputs_raw=read(HERE/"inputs-lock.json");inputs=json.loads(inputs_raw)["files"];root=Path(repository).resolve(strict=True)
 need(all(pin(read(root/name))==identity for name,identity in inputs.items()),"every original source dependency")
 spec=importlib.util.spec_from_file_location("unified3056_complete_graft",HERE/"graft.py")
 g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
 base_raw=read(base);canonical_raw=read(canonical);delta=read(HERE/"canonical-delta.json")
 source,report=g.generate(raw,base_raw,delta,canonical_raw,root)
 need(pin(source)==SOURCE and report["functions"]==3056,"complete newly emitted source")
 need(read(parent)==raw and read(base)==base_raw and read(canonical)==canonical_raw,"all complete parent programs unchanged")
 need(read(HERE/"source-lock.json")==lock_raw and read(HERE/"inputs-lock.json")==inputs_raw,"all complete locks unchanged")
 need({name:pin(read(HERE/name)) for name in own}==own and all(pin(read(root/name))==identity for name,identity in inputs.items()),"all entire producers unchanged")
 report.update(schema="heptatorch.unified-inplace3056.complete-source.v1",own_files=own,original_files=inputs,source_lock=pin(lock_raw),all_complete_inputs_unchanged=True)
 return source,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","base","canonical","repository","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();source,report=compose(a.parent,PARENT["sha256"],a.repository,a.base,a.canonical)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({n:report[n] for n in ("status","source","functions")},sort_keys=True))
if __name__=="__main__":main()
