"""Bind the unchanged480/25 suite to actual portable six-report cold-build custody."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,shutil
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def edits(before,changes):
 value=before.decode();rows=[]
 for a,b in changes:
  need(value.count(a)==1,'one exact whole source edit '+a[:100]);value=value.replace(a,b,1);rows.append(dict(before=a,after=b))
 after=value.encode()
 for r in reversed(rows):
  need(value.count(r['after'])==1,'one exact whole inverse');value=value.replace(r['after'],r['before'],1)
 need(value.encode()==before,'whole original controller inverse');return after,dict(basis=pin(before),derived=pin(after),edits=rows)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
PORTABLE='''def validate_portable(R,binding,proof,parent):
    need=R.need;portable=binding['portable'];current=proof['portable_source_path_inverse'];previous=parent['portable_parent_path_inverse']
    need(set(portable)=={'source_index','parent_source_index','source_inputs','parent_source_inputs'},'closed portable qualification binding')
    need(proof['source_lock']==portable['source_index']and parent['source_lock']==portable['parent_source_index']
         and current['parent_source_index']==portable['parent_source_index'],'entire actual portable source-index chain')
    need(current['whole_original_inverse']and current['explicit_checker_path_literals']==2 and current['checker_inverse_edits']==9
         and current['unchanged_original_helpers']==['need','pin','encode','ident','read','save','module','closed','verify_patch','derive_unit']
         and current['original_HIA_and_limits_preserved']and not current['old_physical_qualification_transferred'],
         'complete exact portable v3 whole checker path inverse and original HIA/limits')
    need(current['original_v3_source_index']==dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')
         and current['original_v2_source_index']==dict(bytes=1711,sha256='5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90'),
         'whole original9 and13 source packages retained inside actual source proof')
    need(previous['explicit_path_literals']==5 and previous['whole_forward_equal']and previous['whole_reverse_equal']
         and previous['all_original_predicates_preserved']and not previous['old_physical_qualification_transferred'],
         'complete original grandparent checks through five explicit paths')
    need(len(proof['inputs'])==portable['source_inputs']and len(parent['inputs'])==portable['parent_source_inputs'],
         'all actual portable and inherited physical inputs')

'''
CHECK='''"""Closed26 portable controller and entire original20 source gate."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,proof):
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'whole explicit inverse identities');text=before.decode()
 for r in proof['edits']:
  need(text.count(r['before'])==1,'one forward edit');text=text.replace(r['before'],r['after'],1)
 need(text.encode()==after,'whole forward equality')
 for r in reversed(proof['edits']):
  need(text.count(r['after'])==1,'one reverse edit');text=text.replace(r['after'],r['before'],1)
 need(text.encode()==before,'whole original reverse equality')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def fn(t,name):return next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name)
def check(root):
 root=Path(root);lock=json.loads((root/'source-lock.json').read_bytes());names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(names)==26 and len(lock['files'])==25 and not any(p.is_symlink()for p in root.rglob('*'))
      and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed complete26 portable sources')
 for row in lock['files']:
  p=root/row['path'];s=p.lstat();b=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(b)=={k:row[k]for k in('bytes','sha256')},'whole portable source bytes/modes')
  if p.suffix=='.py':compile(b,str(p),'exec')
 old=module(root/'basis/source_check.py','portable480_original20_gate').check(root/'basis')
 need(old['status']=='PASS_SOURCE_ONLY'and old['source_files']==20 and old['current_full_six_report_physical_admission_required']and old['original14_limits_unchanged']and old['original480_observer_unchanged'],'entire original20 and all older gates')
 d=json.loads((root/'derivation.json').read_bytes())
 for name in('run','admission'):inverse((root/'basis'/(name+'.py')).read_bytes(),(root/(name+'.py')).read_bytes(),d[name])
 trees=[ast.parse((root/x).read_bytes())for x in('basis/run.py','run.py')]
 for name in('need','pin','encode','identity','read','module','recorded_input','admit_paired'):
  need(ast.dump(fn(trees[0],name),include_attributes=False)==ast.dump(fn(trees[1],name),include_attributes=False),'unchanged whole original helper '+name)
 limits=lambda t:[ast.dump(n,include_attributes=False)for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='LIMITS'for x in n.targets)]
 need(limits(trees[0])==limits(trees[1]),'entire original14 limits')
 observations=lambda t:[ast.dump(n,include_attributes=False)for n in ast.walk(fn(t,'main'))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='observe_all']
 need(observations(trees[0])==observations(trees[1])and len(observations(trees[1]))==1,'entire unchanged original480 observation')
 at=[ast.parse((root/x).read_bytes())for x in('basis/admission.py','admission.py')]
 for name in('validate_layout','recorded'):
  need(ast.dump(fn(at[0],name),include_attributes=False)==ast.dump(fn(at[1],name),include_attributes=False),'whole original layout and physical helper '+name)
 binding=json.loads((root/'binding.json').read_bytes());need(binding['scope']=='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE'and binding['desktop9e83_status']=='UNKNOWN','explicit new portable physical scope')
 return dict(schema='scan3924.portable.complete480-controller-source.v3',status='PASS_SOURCE_ONLY',scope='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE',source_files=26,inherited_source_gate=old,
  original14_limits_unchanged=True,deadline_seconds=1200,original480_observer_unchanged=True,original25_controls_unchanged=True,original_fixed_reference_unchanged=True,current_full_six_report_physical_admission_required=True,
  numerical_qualification_granted=False,native_executed=False,reference_reexecuted=False,desktop9e83_status='UNKNOWN',old_physical_qualification_transferred=False)
'''
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--paired-root',type=Path,required=True);ap.add_argument('--suite-root',type=Path,required=True);ap.add_argument('--reference',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();os.umask(0o022)
 pairroot=a.paired_root.resolve(strict=True);suite=a.suite_root.resolve(strict=True);output=a.output.absolute();basis=suite/'controller'
 need(pin((basis/'source-lock.json').read_bytes())==dict(bytes=3051,sha256='dcf520f35483a1abdc39e3e51fc7c11dd17ec753eb9e3c49fd70269e678797c3'),'entire original formal20 controller source lock')
 names=dict(paired='paired.json',source_proof='complete-source.json',parent_source_proof='complete-source-parent-v2.json',grandparent_source_proof='complete-source-parent-v2-parent.json',first_build='native-first/build.json',second_build='native-second/build.json')
 reports={k:json.loads((pairroot/n).read_bytes())for k,n in names.items()};pins={k:pin((pairroot/n).read_bytes())for k,n in names.items()};pair=reports['paired'];proof=reports['source_proof'];parent=reports['parent_source_proof'];grand=reports['grandparent_source_proof']
 need(pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'and pair['native']==dict(bytes=13639680,sha256='e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603'),'actual whole portable cold pair')
 pins.update(image=pair['native'],source=pair['source'],projected=pair['projected_source'])
 reference=a.reference.resolve(strict=True);refpin=pin(reference.read_bytes());need(refpin==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2'),'whole fixed original480 reference')
 output.mkdir(parents=True,exist_ok=False);controller=output/'controller';controller.mkdir();shutil.copytree(basis,controller/'basis')
 for name in('observer','pure'):shutil.copytree(suite/name,output/name)
 binding=dict(schema='scan3924.rank5.portable-primary-binding.v3',scope='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE',pins=pins,counts=dict(paired_inputs=len(pair['inputs']),source_inputs=len(proof['inputs']),parent_source_inputs=len(parent['inputs']),grandparent_source_inputs=len(grand['inputs']),external_calls=31898),
  root=str(output),reference=str(reference),reference_pin=refpin,desktop9e83_status='UNKNOWN',current_pair_root=str(pairroot),portable=dict(source_index=proof['source_lock'],parent_source_index=parent['source_lock'],source_inputs=len(proof['inputs']),parent_source_inputs=len(parent['inputs'])))
 save(controller/'binding.json',enc(binding))
 raw=(basis/'run.py').read_bytes();tree=ast.parse(raw);changes=[]
 for name,value in dict(ROOT='Path('+repr(str(output))+')',BUILD=repr(pins['first_build']),PROOF=repr(pins['source_proof']),PAIR=repr(pins['paired']),SECOND_BUILD=repr(pins['second_build']),CURRENT_PAIR_ROOT='Path('+repr(str(pairroot))+')').items():
  n=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));changes.append((ast.get_source_segment(raw.decode(),n),name+'='+value))
 changes.extend([("host_scope='PRIMARY_CURRENT_PAIRED_IMAGE'","host_scope='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE'"),("schema='scan3924.rank5.complete480.paired31.primary.v3'","schema='scan3924.rank5.complete480.paired31.portable-primary.v3'")]);run,rp=edits(raw,changes);save(controller/'run.py',run)
 before=(basis/'admission.py').read_bytes();changes=[
  ("SCOPE = 'PRIMARY_CURRENT_PAIRED_IMAGE'","SCOPE = 'PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE'"),
  ("'desktop9e83_status','current_pair_root'}","'desktop9e83_status','current_pair_root','portable'}"),
  ("binding['schema']=='scan3924.rank5.primary-binding.v3'","binding['schema']=='scan3924.rank5.portable-primary-binding.v3'"),
  ("proof['source_lock']==pair['source_index']==dict(bytes=1174,sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39')","proof['source_lock']==pair['source_index']==binding['portable']['source_index']"),
  ("len(proof['inputs'])==binding['counts']['source_inputs']==98","len(proof['inputs'])==binding['counts']['source_inputs']==binding['portable']['source_inputs']"),
  ("proof['source_lock']==dict(bytes=1711,sha256='5e5d70a49db446fd579ec2180e98910bbeba78adc38d8442dc607bc7341e6c90')","proof['source_lock']==binding['portable']['parent_source_index']"),
  ("len(proof['inputs'])==binding['counts']['parent_source_inputs']==90","len(proof['inputs'])==binding['counts']['parent_source_inputs']==binding['portable']['parent_source_inputs']"),
  ("    validate_inherited_sources(previous,binding,parent,grandparent)\n","    validate_inherited_sources(previous,binding,parent,grandparent)\n    validate_portable(R,binding,proof,parent)\n"),
  ('def recorded(R,path,want):\n',PORTABLE+'def recorded(R,path,want):\n')]
 after,apf=edits(before,changes);save(controller/'admission.py',after);save(controller/'source_check.py',CHECK.encode());save(controller/'derivation.json',enc(dict(schema='scan3924.portable480.complete-source-inverse.v3',run=rp,admission=apf,original480_25_source_unchanged=True,reference_reexecuted=False,native_executed=False)))
 rows=[]
 for f in sorted(controller.rglob('*')):
  if f.is_file():f.chmod(0o644);rows.append(dict(path=f.relative_to(controller).as_posix(),**pin(f.read_bytes())))
 need(len(rows)==25,'closed26 controller');save(controller/'source-lock.json',enc(dict(schema='scan3924.portable480.controller-source.v3',files=rows)))
 spec=importlib.util.spec_from_file_location('portable480_gate',controller/'source_check.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);gate=m.check(controller)
 save(output/'preparation.json',enc(dict(schema='scan3924.portable480.preparation.v3',status='PASS_SOURCE_ONLY',source_gate=gate,binding=binding,source_lock=pin((controller/'source-lock.json').read_bytes()))));print(json.dumps(dict(status=gate['status'],source_files=26,source_lock=pin((controller/'source-lock.json').read_bytes()),counts=binding['counts']),sort_keys=True))
if __name__=='__main__':main()
