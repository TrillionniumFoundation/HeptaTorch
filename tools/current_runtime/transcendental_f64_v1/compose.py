#!/usr/bin/env python3
"""Compose F64 unary functions while checking the entire inherited HIA source."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import emit
CHECKER_SHA='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'

def compose(parent):
 checker=HERE/'source-checker.py'
 raw_checker=checker.read_bytes()
 if hashlib.sha256(raw_checker).hexdigest()!=CHECKER_SHA:
  raise ValueError('complete original source/SSA checker')
 spec=importlib.util.spec_from_file_location('f64_2448_inherited_source_checker',checker)
 h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
 inputs={}
 def capture(path):
  path=Path(path).resolve(strict=True);raw=h.read(path);pin=dict(bytes=len(raw),sha256=h.sha(raw))
  h.need(inputs.setdefault(str(path),pin)==pin,'complete source inputs remain stable')
  return raw
 parent_raw=capture(parent)
 for path in sorted(HERE.rglob('*')):
  h.need(not path.is_symlink(),'ordinary explicitly frozen extension sources')
  if path.is_file() and '__pycache__' not in path.parts:capture(path)
 source,kernels,proof=emit.generate(parent_raw)
 before,after,authored=h.functions(parent_raw),h.functions(source),h.functions(kernels)
 h.need(len(before)==2436 and len(after)==2448 and len(authored)==12,'whole source populations')
 h.need(h.external(before)==h.external(after),'no new external dependency')
 names=set(after)-set(before)|{'unary'}
 for name in sorted(names):
  body=after[name];h.check_function(name,body)
  h.need(all(m[1].decode() in after for m in h.CALL.finditer(body)),'all authored direct callees bound')
  edges={}
  for block in re.split(rb'(?=^block )',body,flags=re.M)[1:]:
   label=re.match(rb'block (\w+)\(',block)[1]
   edges[label]={target for line in block.splitlines() if line.startswith((b'  jump ',b'  branch '))
    for target in re.findall(rb'(\w+)\([^()]*\)',line)}
  visited=set();pending=[re.search(rb'entry\((\w+)\)',body)[1]]
  while pending:
   label=pending.pop()
   if label not in visited:visited.add(label);pending.extend(edges[label])
  h.need(visited==set(edges),'all new native blocks reachable')
 dependencies=set();pending=list(names)
 while pending:
  name=pending.pop()
  for match in h.CALL.finditer(after[name]):
   callee=match[1].decode()
   if callee in after and callee not in dependencies:
    dependencies.add(callee);pending.append(callee)
 for path,pin in inputs.items():
  raw=h.read(path);h.need(pin==dict(bytes=len(raw),sha256=h.sha(raw)),'every complete source input unchanged')
 proof.update(status='PASS_COMPLETE_SOURCE_INVERSE',functions=2448,parent_functions=2436,
  parent={k:proof['parent'][k] for k in ('bytes','sha256')},
  source={k:proof['source'][k] for k in ('bytes','sha256')},inputs=inputs,
  complete_transitive_dependency_identities={name:dict(bytes=len(after[name]),sha256=h.sha(after[name])) for name in sorted(dependencies)},
  unchanged_external_dependencies=sorted(h.external(before)),new_external_dependencies=[],
  native_blocks_and_callees_validated=True,partition_units_not_inferred=True)
 return source,kernels,proof

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();source,kernels,proof=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'aggregate.hepta').write_bytes(source);(a.output/'kernels.hepta').write_bytes(kernels)
 (a.output/'source-admission.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:proof[k] for k in ('status','functions','source','complete_parent_inverse')}))
if __name__=='__main__':main()
