#!/usr/bin/env python3
"""Closed source admission for the ordinary F64 leaf-view successor."""
import argparse,ast,hashlib,importlib.util,json,stat,subprocess,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def check_files(raws,modes,locked):
 need(set(raws)==set(locked),'closed complete package')
 for name,expected in locked.items():
  need(pin(raws[name])==expected,'whole source pin '+name)
  need(modes[name]==0o644,'source mode '+name)
def inverse(basis,derived,record):
 need(pin(basis)==record['basis'] and pin(derived)==record['derived'],'whole composer pins')
 a=basis.decode()
 for e in record['edits']:
  need(a.count(e['before'])==1,'unique composer forward');a=a.replace(e['before'],e['after'],1)
 need(a.encode()==derived,'whole composer forward')
 for e in reversed(record['edits']):
  need(a.count(e['after'])==1,'unique composer reverse');a=a.replace(e['after'],e['before'],1)
 need(a.encode()==basis,'whole composer reverse')
def check_candidate(M,B,parent,actual,report):
 need(pin(parent)==M.PARENT,'whole immutable parent')
 old=B.parse_source(parent)['definitions'];added,changed,ignored=M.derive(old)
 expected=parent[:parent.index(b'fn ')]+b''.join(changed.get(n,b) for n,b in old.items())+b''.join(added.values())
 need(actual==expected,'whole independently reconstructed candidate')
 need(report['source']==pin(actual) and report['parent']==pin(parent),'actual proof whole pins')
 need(report['functions']==3790 and report['whole_parent_inverse'] is True,'full census and parent inverse')
 need(report['whole_inputs_rechecked'] is True and report['checker_inputs']==M.CHECKERS,'complete checker readback')
 current=B.parse_source(actual)['definitions']
 need(len(current)==3790 and all(current[n]==b for n,b in old.items() if n not in changed),'all unrelated bodies unchanged')
 need(set(report['new_functions'])==set(added),'four new helpers')
 for r in report['changed_functions']:
  need(r['before']==pin(old[r['name']]) and r['after']==pin(changed[r['name']]),'changed function proof')
 need([r['name'] for r in report['changed_functions']]==list(changed),'exact changed functions')
 return dict(changed=list(changed),added=list(added),unchanged=len(old)-len(changed))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;lock=json.loads((root/'source-lock.json').read_bytes())
 allfiles=[x for x in root.rglob('*') if x.is_file()];need(not any(x.is_symlink() for x in root.rglob('*')),'no source symlinks')
 raws={x.relative_to(root).as_posix():x.read_bytes() for x in allfiles if x.name!='source-lock.json'}
 modes={x.relative_to(root).as_posix():stat.S_IMODE(x.stat().st_mode) for x in allfiles if x.name!='source-lock.json'}
 check_files(raws,modes,lock['files']);inverse(raws['basis-compose.py'],raws['compose.py'],json.loads(raws['composer-inverse.json']))
 for n,b in raws.items():
  if n.endswith('.py'):ast.parse(b);compile(b,n,'exec')
 a.output.mkdir(parents=True,exist_ok=False)
 cmd=[sys.executable,'-I','-S','-B',str(root/'compose.py'),'--parent',str(a.parent),'--checkers',str(root/'checkers'),'--output',str(a.output/'source')]
 child=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,env={'PATH':''})
 (a.output/'compose.stdout').write_bytes(child.stdout);(a.output/'compose.stderr').write_bytes(child.stderr)
 save(a.output/'compose-process.json',dict(argv=cmd,returncode=child.returncode,stdout=pin(child.stdout),stderr=pin(child.stderr),both_eof=True,timeout_seconds=1200))
 need(child.returncode==0 and not child.stderr,'actual isolated complete composer')
 M=load(root/'compose.py','leafview_composer');B=M.module(root/'checkers/basis-dense-builder.py','leafview_builder_again')
 parent=a.parent.read_bytes();actual=(a.output/'source/aggregate.hepta').read_bytes();report=json.loads((a.output/'source/source-admission.json').read_bytes())
 details=check_candidate(M,B,parent,actual,report)
 refused=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,KeyError,AssertionError):refused.append(name)
  else:raise ValueError('bad source input accepted '+name)
 missing=dict(raws);missing.pop('compose.py');reject('missing complete producer',lambda:check_files(missing,modes,lock['files']))
 extra=dict(raws);extra['unexpected.py']=b'x=1\n';reject('extra source',lambda:check_files(extra,modes,lock['files']))
 changed=dict(raws);changed['checkers/basis-source-checker.py']+=b'\n';reject('checker whole byte mutation',lambda:check_files(changed,modes,lock['files']))
 badmode=dict(modes);badmode['compose.py']=0o600;reject('source mode mutation',lambda:check_files(raws,badmode,lock['files']))
 reject('parent whole byte mutation',lambda:check_candidate(M,B,parent+b'\n',actual,report))
 reject('new domain body mutation',lambda:check_candidate(M,B,parent,actual.replace(b'  expected_flags:u64 = bit.or(shifted,view_one)',b'  expected_flags:u64 = bit.or(shifted,shifted)',1),report))
 altered=json.loads(json.dumps(report));altered['changed_functions'][0]['before']['sha256']='0'*64;reject('original function proof mutation',lambda:check_candidate(M,B,parent,actual,altered))
 check_files({n:(root/n).read_bytes() for n in raws},{n:stat.S_IMODE((root/n).stat().st_mode) for n in raws},lock['files'])
 need(a.parent.read_bytes()==parent,'complete parent reread')
 result=dict(schema='heptatorch.f64-leaf-view-requires.closed-source.v1',status='PASS_COMPLETE_SOURCE_AND_SEVEN_REFUSAL_CONTROLS',files=len(raws)+1,source=pin(actual),source_proof=pin((a.output/'source/source-admission.json').read_bytes()),whole_composer_inverse=True,negative_controls=refused,complete_bodies=details,native_executed=False,reference_recollected=False,original14_qualified=False,original35_qualified=False)
 save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
