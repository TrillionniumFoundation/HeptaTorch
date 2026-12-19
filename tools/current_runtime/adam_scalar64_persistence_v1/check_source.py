#!/usr/bin/env python3
"""Check whole source inverses, the unchanged compiler grammar and native SSA limits."""
import argparse,hashlib,json,re,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CHECKERS=ROOT/'checkers'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(filename,name):
 p=CHECKERS/filename;m=types.ModuleType(name);m.__file__=str(p)
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--source',type=Path,default=ROOT/'source');args=ap.parse_args()
 parser=module('basis-dense-builder.py','whole_dense')
 source_checker=module('basis-source-checker.py','whole_source')
 slots=module('basis-ssa-slot-checker.py','whole_slots')
 folder=args.source;raw=(folder/'aggregate.hepta').read_bytes();report=json.loads((folder/'derivations.json').read_text())
 assert pin(raw)==report['source']
 parsed=parser.parse_source(raw);definitions=parsed['definitions'];assert len(definitions)==report['functions']==3730
 for name,body in definitions.items():source_checker.check_function(name,body)
 rows=slots.inspect_source(raw,parser)
 for row in report['whole_clones']:
  before=(folder/'originals'/(row['original']+'.hepta')).read_bytes();after=definitions[row['derived']]
  assert pin(before)==row['original_pin'] and pin(after)==row['derived_pin']
  cur=before
  for edit in row['edits']:
   a=edit['before'].encode();b=edit['after'].encode();assert cur.count(a)==1;cur=cur.replace(a,b,1)
  assert cur==after
  for edit in reversed(row['edits']):
   a=edit['before'].encode();b=edit['after'].encode();assert cur.count(b)==1;cur=cur.replace(b,a,1)
  assert cur==before
 selected={name:definitions[name] for name in report['added']+report['replaced']}
 imports=sorted({m.decode() for body in selected.values() for m in re.findall(rb'\{"function":"([^" ]+)"\}',body)}-set(selected))
 declarations=[]
 for name in imports:
  header=definitions[name].split(b'\n',1)[0]
  declarations.append(re.sub(rb' entry\([^)]+\)$',b' external()',header)+b'\n')
 focus=b'hia-asm.v1 hepta.hia.program.v8 adam_scalar64_persistence_focused_v1\nexports('+','.join(selected).encode()+b')\n'+b''.join(declarations)+b''.join(selected.values())
 unit=parser.parse_source(focus,unit=True);(folder/'focused-unit.hepta').write_bytes(focus)
 final=dict(status='PASS_WHOLE3730_SOURCE_AND_FOCUSED_ABI',source=pin(raw),functions=len(definitions),highest_ssa_slot=max(row['highest_ssa_slot'] for row in rows),
  whole_inverse_count=len(report['whole_clones']),changed_parent_functions=len(report['replaced']),new_functions=len(report['added']),
  focused_unit=pin(focus),focused_defined_functions=unit['functions'],external_function_imports=imports,
  original_source_checkers={n:pin((CHECKERS/n).read_bytes()) for n in ['basis-dense-builder.py','basis-source-checker.py','basis-ssa-slot-checker.py']},
  native_executed=False,wide_optimizer_step_implemented=False,full_pytorch_rewrite_complete=False)
 (folder/'source-check.json').write_text(json.dumps(final,indent=2,sort_keys=True)+'\n');print(json.dumps(final,sort_keys=True))
if __name__=='__main__':main()
