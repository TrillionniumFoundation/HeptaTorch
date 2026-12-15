#!/usr/bin/env python3
"""Derive a fresh cold build, retaining the full original helper bodies and limits."""
import ast, hashlib, json, shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def write(p,t):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:f.write(t)
def derive(t,changes):
 old=t; edits=[]
 for a,b in changes:
  c=t.count(a);assert c>0 and a!=b,a;t=t.replace(a,b);edits.append(dict(before=a,after=b,count=c))
 back=t
 for e in reversed(edits):
  assert back.count(e['after'])==e['count'],e;back=back.replace(e['after'],e['before'])
 assert back==old;ast.parse(t);return t,edits
def main():
 old_inverse=json.loads((HERE/'parent228/whole-inverse.json').read_text());migration=json.loads((HERE/'generated-v1/whole-inverse.json').read_text())
 old=(HERE/'parent228.hepta').read_text();candidate=(HERE/'generated-v1/aggregate.hepta').read_text()
 parent=old
 for r in old_inverse['replaced']:assert parent.count(r['after'])==1;parent=parent.replace(r['after'],r['before'],1)
 for r in reversed(old_inverse['added']):assert parent.count(r['body'])==1;parent=parent.replace(r['body'],'',1)
 assert pin(parent.encode())==old_inverse['parent'];write(HERE/'parent2115.hepta',parent)
 byname={r['before_name']:r for r in migration['whole_functions']}
 combined=dict(parent=old_inverse['parent'],candidate=pin(candidate.encode()),original_order=old_inverse['original_order'],
  added=[dict(name=byname[r['name']]['after_name'],body=byname[r['name']]['after']) for r in old_inverse['added']],
  replaced=[dict(name=r['name'],before=r['before'],after=byname[r['name']]['after']) for r in old_inverse['replaced']],
  complete228_ancestor_inverse=pin((HERE/'parent228/whole-inverse.json').read_bytes()),complete_wire60001_inverse=pin((HERE/'generated-v1/whole-inverse.json').read_bytes()))
 back=candidate
 for r in combined['replaced']:assert back.count(r['after'])==1;back=back.replace(r['after'],r['before'],1)
 for r in reversed(combined['added']):assert back.count(r['body'])==1;back=back.replace(r['body'],'',1)
 assert back==parent;write(HERE/'generated-v1/whole-2115-inverse.json',json.dumps(combined,indent=2)+'\n')
 reader0=(HERE/'parent228/cold-source-v1/artifacts39.py').read_text()
 reader,redits=derive(reader0,[('typed_saved_adleaf2136_v1','typed_saved_adleaf60001_2136_v1')]);write(HERE/'cold-source-v1/artifacts39.py',reader)
 before=(HERE/'parent228/cold-source-v1/build.py').read_text(); tree=ast.parse(before)
 assigns={n.targets[0].id:n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
 fixed=ast.literal_eval(assigns['FIXED'].value);repository=HERE/'repository';repository.mkdir()
 original=Path(ast.literal_eval(assigns['REPOSITORY'].value))
 for name in ast.literal_eval(assigns['FIXED_INPUT_NAMES'].value):
  raw=(original/name).read_bytes();actual=pin(raw);assert all(actual[k]==v for k,v in fixed[name].items()),name
  dst=repository/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);dst.chmod(0o600)
 ancestor=Path(ast.literal_eval(assigns['ANCESTOR_BUILD'].value));a=ancestor.read_bytes();assert pin(a)==ast.literal_eval(assigns['ANCESTOR_BUILD_PIN'].value)
 (HERE/'ancestor-build2073.py').write_bytes(a)
 tools=Path(ast.literal_eval(assigns['ORIGINAL_TOOLS'].value));(HERE/'original-tools').mkdir()
 toolnode=assigns['TOOL_PINS'].value
 assert isinstance(toolnode,ast.Dict) and all(isinstance(v,ast.Call) and isinstance(v.func,ast.Name) and v.func.id=='dict' and not v.args and all(k.arg is not None for k in v.keywords) for v in toolnode.values)
 toolpins={ast.literal_eval(k):{kw.arg:ast.literal_eval(kw.value) for kw in v.keywords} for k,v in zip(toolnode.keys,toolnode.values)}
 for name,expected in toolpins.items():
  raw=(tools/name).read_bytes();assert all(pin(raw)[k]==v for k,v in expected.items());dst=HERE/'original-tools'/name;dst.write_bytes(raw);dst.chmod(0o500)
 values=dict(REPOSITORY=str(repository),OUTPUT=str(HERE/'own-execution-v1/own-cold-v1'),PROFILE='typed_saved_adleaf60001_2136_v1',ORIGINAL_TOOLS=str(HERE/'original-tools'),PARENT_SOURCE=str(HERE/'parent2115.hepta'),CANDIDATE_SOURCE=str(HERE/'generated-v1/aggregate.hepta'),CANDIDATE_PIN=pin(candidate.encode()),SOURCE_INVERSE=str(HERE/'generated-v1/whole-2115-inverse.json'),SOURCE_INVERSE_PIN=pin((HERE/'generated-v1/whole-2115-inverse.json').read_bytes()),ANCESTOR_BUILD=str(HERE/'ancestor-build2073.py'),ARTIFACT_READER=str(HERE/'cold-source-v1/artifacts39.py'),ARTIFACT_READER_PIN=pin(reader.encode()))
 changes=[(ast.get_source_segment(before,assigns[n]),n+' = '+repr(v)) for n,v in values.items()]
 changes += [("'saved_adleaf228_","'saved_adleaf60001_"),('heptatorch.typed-saved-adleaf2136.local-cold.v1','heptatorch.typed-saved-adleaf60001-2136.local-cold.v1')]
 after,edits=derive(before,changes);write(HERE/'cold-source-v1/build.py',after)
 oldf={n.name:ast.get_source_segment(before,n) for n in tree.body if isinstance(n,ast.FunctionDef)};newf={n.name:ast.get_source_segment(after,n) for n in ast.parse(after).body if isinstance(n,ast.FunctionDef)}
 assert oldf.keys()==newf.keys();assert [n for n in oldf if oldf[n]!=newf[n]]==['main']
 for key in ['PROCESS_LIMITS','BACKEND_LIMITS','FIXED','FIXED_INPUT_NAMES','TOOL_PINS']:
  newa=next(n for n in ast.parse(after).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id==key)
  assert ast.get_source_segment(before,assigns[key])==ast.get_source_segment(after,newa)
 runner0=(HERE/'parent228/run-cold-supervised.py').read_text()
 runner,runedits=derive(runner0,[("REPO=Path('/workspace/scratch/96be4b2d4f31/root_cold2073/extracted/workspace')","REPO=ROOT/'repository'"),('heptatorch.saved-adleaf228.own-cold-complete-archive.v1','heptatorch.saved-adleaf60001.own-cold-complete-archive.v1')]);write(HERE/'run-cold-supervised.py',runner)
 proof=dict(schema='heptatorch.saved-adleaf60001.own-cold-derivation.v1',before=before,after=after,edits=edits,reader=dict(before=reader0,after=reader,edits=redits),runner=dict(before=runner0,after=runner,edits=runedits),unchanged_helpers=[n for n in oldf if oldf[n]==newf[n]],functions=2136,objects=39,processes=40,artifacts=123,limits_unchanged=True,actual_native=None)
 write(HERE/'cold-source-v1/whole-inverse.json',json.dumps(proof,indent=2)+'\n');(HERE/'own-execution-v1').mkdir()
 print(json.dumps(dict(build=pin(after.encode()),reader=pin(reader.encode()),whole_inverse=pin((HERE/'cold-source-v1/whole-inverse.json').read_bytes()),source=pin(candidate.encode()),unchanged_helpers=proof['unchanged_helpers'],actual_native=None),sort_keys=True))
if __name__=='__main__':main()
