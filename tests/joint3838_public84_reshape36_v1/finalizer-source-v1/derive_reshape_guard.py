#!/usr/bin/env python3
"""Retain the original three-phase supervisor for independent reshape36."""
from pathlib import Path
import argparse,ast,hashlib,json
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();old=a.basis.read_bytes()
 assert pin(old)==dict(bytes=5985,sha256='925821a8d4d9c5061c043ed7e1b798ead93b648d0d075a2f61bda8a1ef9b65f9')
 text=old.decode();changes=[]
 def edit(before,after):
  nonlocal text
  assert text.count(before)==1;text=text.replace(before,after);changes.append(dict(before=before,after=after,count=1))
 edit('ordinary public84 and strict raw comparison','ordinary public reshape36 and strict raw comparison')
 edit('dict(bytes=1928520,sha256="95836d4713d8719e01547fee9816183fd037822d47b8aa35cd7fad86d5f17382")','dict(bytes=1927496,sha256="46f754a0b39ff124d59bdef209f196c31afe90548cd532fca27751563f3db20b")')
 edit('  arguments=[HERE/"observer/run.py","--source-root",a.source_root,"--source-package",a.source_package,"--build-root",a.build_root,"--basis",a.basis,"--admission-package",HERE/"admission"]','  binding_raw=read(HERE/"runtime-binding.json")\n  arguments=[HERE/"native/run.py","--source-root",a.source_root,"--source-package",a.source_package,"--build-root",a.build_root,"--basis",a.basis,"--admission-package",HERE/"admission","--binding",HERE/"runtime-binding.json","--binding-sha256",pin(binding_raw)["sha256"]]')
 edit('source["status"]=="PASS_COMPLETE_LEAFVIEW_AD_DIAGNOSTIC_SOURCE"and source["cases"]==84','source["status"]=="PASS_COMPLETE_SOURCE_AND_PAIRED_ADMISSION"and source["cases"]==36')
 edit('native["cases"]==len(native["rows"])==84','native["cases"]==len(native["rows"])==36')
 edit('"complete actual84 native population"','"complete actual36 native population"')
 edit('binding=json.loads(read(HERE/"observer/runtime-admission-inputs.json"))','binding=json.loads(read(HERE/"runtime-binding.json"))')
 edit('"--package",HERE/"observer"','"--package",HERE/"native"')
 begin=text.index('  need(strict["status"]==');end=text.index('\n  report.update(',begin)
 edit(text[begin:end],'  need(strict["status"]=="PASS_FIXED_TORCH_RESHAPE24_AND_PUBLIC_REFUSAL12"and strict["cases"]==strict["passed"]==36 and strict["failed"]==0 and strict["fixed_reference_snapshots"]==160 and strict["expected_snapshots"]==179 and strict["fields"]==2240 and strict["negative_atomic_fields"]==126 and strict["difference_count"]==0 and strict["exact_refusals"]==12 and len(strict["negative_controls"])==21 and not strict["forbidden_execution_events"],"complete unchanged24 positive/12 refusal/160 fixed14 snapshots and21 strict controls")')
 edit('status="PASS_RETAIN800_PUBLIC_AD84_STRICT14",source=binding["source"],native=image,cases=84,snapshots=504,fields=7056,successful_backward=72,Saved_errors=12','status="PASS_RETAIN800_PUBLIC_RESHAPE36_STRICT14",source=binding["source"],native=image,cases=36,positive_cases=24,refusal_cases=12,snapshots=179,fixed_reference_snapshots=160,fields=2240,negative_atomic_fields=126,exact_refusals=12')
 edit('status="FAIL_RETAIN800_PUBLIC_AD84_CHAIN"','status="FAIL_RETAIN800_PUBLIC_RESHAPE36_CHAIN"')
 new=text.encode();ast.parse(new);back=text
 for e in reversed(changes):assert back.count(e['after'])==1;back=back.replace(e['after'],e['before'])
 assert back.encode()==old
 def node(raw,name):return next(n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.FunctionDef)and n.name==name)
 preserved=[]
 for name in ['need','pin','ident','save','module','phase','read']:
  x,y=node(old,name),node(new,name);assert ast.get_source_segment(old.decode(),x)==ast.get_source_segment(new.decode(),y)and ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False);preserved.append(name)
 a.output.mkdir(parents=True,exist_ok=False)
 for n,b in {'basis-guard.py':old,'guard.py':new,'guard-inverse.json':(json.dumps(dict(original=pin(old),derived=pin(new),changes=changes,complete_original_functions=preserved,original_phase_seconds=1200,original_outer_seconds=3600,source_only=True),sort_keys=True,indent=2)+'\n').encode()}.items():
  with (a.output/n).open('xb')as f:f.write(b)
  (a.output/n).chmod(0o644)
 print(json.dumps(dict(status='PASS_WHOLE_THREE_PHASE_GUARD_DERIVATION_ONLY',guard=pin(new),whole_edits=len(changes),unchanged_functions=preserved,phase_seconds=1200,outer_seconds=3600,native_executed=False),sort_keys=True))
if __name__=='__main__':main()
