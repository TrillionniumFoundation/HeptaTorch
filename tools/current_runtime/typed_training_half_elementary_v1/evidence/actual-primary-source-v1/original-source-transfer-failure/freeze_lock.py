#!/usr/bin/env python3
"""Freeze whole native bodies and all complete parent/current dependency closures."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--repository",type=Path,required=True);a=p.parse_args()
 c=load(HERE/"compose.py","halfgraph_lock_whole_composer");e=load(HERE/"emit.py","halfgraph_lock_whole_emitter");b=load(HERE/"build.py","halfgraph_lock_whole_builder");root=a.repository.resolve(strict=True)
 transition=load(HERE/"adaptation.py","halfgraph2962_complete_transition");transition.verify(root)
 raw=c.read(a.parent,dict(bytes=c.PARENT_BYTES,sha256=c.PARENT));transition.verify_parent(raw)
 source,kernels,emission=e.generate(raw,root);effective,build=b.derive(root)
 common=load(root/c.COMMON,"halfgraph_lock_entire_common");checker=load(root/common.CHECKER,"halfgraph_lock_entire_checker")
 old,new=c.functions(raw),c.functions(source);authored=c.functions(kernels);allowed=checker.external(old)
 original_roots=sorted(set(e.CHANGED)|{n for n in c.UNCHANGED}|{n for body in authored.values() for n in (m[1].decode() for m in c.CALL.finditer(body)) if n in old})
 current,external=c.closure(new,authored,allowed);previous,oldexternal=c.closure(old,original_roots,allowed)
 producers=sorted({e.DSL,c.COMMON,c.STRICT_PARSER,common.CHECKER,common.BLOCKS,common.ROUTES,common.READONLY,common.CONTRACT,b.ORIGINAL}|{str(path.relative_to(root)) for path in transition.source_paths(root)})
 lock=dict(schema="heptatorch.typed-training-half-elementary2975.source-lock.v1",parent_source=c.identity(raw),source=c.identity(source),kernels=c.identity(kernels),functions=len(new),
  changed_functions=list(e.CHANGED),added_functions=emission["added_functions"],original_bodies={n:c.identity(old[n]) for n in e.CHANGED},
  emitter=c.identity(c.read(HERE/"emit.py")),builder=c.identity(c.read(HERE/"build.py")),
  actual_dependency_closure=current,actual_external_closure=external,parent_dependency_roots=original_roots,parent_dependency_closure=previous,parent_external_closure=oldexternal,
  producer_files={p:c.identity(c.read(root/p)) for p in producers},
  original2962_unchanged_functions=len(old)-len(e.CHANGED),whole_original_parent_inverse=True,
  numerical_qualification=False)
 files={"kernels.hepta":kernels,"emission.json":(json.dumps(emission,sort_keys=True,indent=2)+"\n").encode(),
  "build-derivation.json":(json.dumps(build,sort_keys=True,indent=2)+"\n").encode(),
  "source-lock.json":(json.dumps(lock,sort_keys=True,indent=2)+"\n").encode()}
 for name,raw in files.items():
  path=HERE/name;c.need(not path.exists(),"fresh source freeze target "+name);path.write_bytes(raw)
 print(json.dumps({"status":"PASS_FROZEN_SOURCE_PREPARATION_ONLY","source":lock["source"],"functions":len(new),"actual_dependencies":len(current),"parent_dependencies":len(previous)},sort_keys=True))
if __name__=="__main__":main()

