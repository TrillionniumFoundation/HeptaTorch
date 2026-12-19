from pathlib import Path
import ast,hashlib,json,shutil,subprocess,sys,base64
R=Path(__file__).resolve().parent
O=R/'joint3837-source-stage-v1';P=O/'package';P.mkdir(parents=True,exist_ok=False)
old=R/'reshape113-whole-source-v1/package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
def inverse(raw,edits):
 after=raw
 for e in edits:
  assert after.count(e['before'])==e.get('count',1),(e['before'][:80],after.count(e['before']));after=after.replace(e['before'],e['after'])
 restored=after
 for e in reversed(edits):
  assert restored.count(e['after'])==e.get('count',1),e['after'][:80];restored=restored.replace(e['after'],e['before'])
 assert restored==raw;return after,dict(original=pin(raw.encode()),derived=pin(after.encode()),edits=edits,whole_forward=True,whole_reverse=True)
shutil.copytree(R/'f32-saved-fill-source-v1',P/'fill');shutil.copytree(R/'f64-reshape113-source-final-v1',P/'reshape');shutil.copytree(old/'parent-admission',P/'parent-admission')
write(P/'basis-process.py',(old/'basis-process.py').read_bytes());write(P/'compose.py',(R/'joint3837-compose.py').read_bytes())
s=(old/'source_stage.py').read_text();ed=[]
def change(before,after,count=1):ed.append(dict(before=before,after=after,count=count))
change('Full current3836 parent admission, one-body graft and all original source grammar/SSA/ABI/DAG checks.','Full current3836 parent admission, two whole component projections and all original grammar/SSA/ABI/DAG checks.')
change("Graft=module(HERE/'component/graft.py','f64reshape113_complete_one_function_graft');graft=Graft.compose(a.parent_source_root/'aggregate.hepta',out/'grafted')","Graft=module(HERE/'compose.py','joint3837_complete_component_composition');graft=Graft.compose(a.parent_source_root/'aggregate.hepta',out/'grafted')")
change("  old_body=read(HERE/'component/before-to_command.hepta');new_body=read(HERE/'component/to_command.hepta')\n  need(candidate.replace(new_body,old_body,1)==before and candidate.count(new_body)==1,'whole current source reversible to admitted exact parent')", "  fill_old=read(HERE/'fill/before-admit.hepta');fill_new=read(HERE/'fill/admit.hepta');helper=read(HERE/'fill/f32savedfill3836_metadata.hepta')\n  old_body=read(HERE/'reshape/before-to_command.hepta');new_body=read(HERE/'reshape/to_command.hepta')\n  need(candidate.endswith(helper)and candidate.count(new_body)==candidate.count(fill_new)==1 and candidate[:-len(helper)].replace(fill_new,fill_old,1).replace(new_body,old_body,1)==before,'whole two-target source reversible to admitted exact parent')\n  need(graft['both_component_projections_whole_equal']and graft['both_composition_orders_whole_equal'],'complete independent component projections')")
change("checked['functions']==3836", "checked['functions']==3837")
change("checked['calls']==parent_checks['calls']+2", "checked['calls']==parent_checks['calls']+27")
change("'exact two calls and original SSA slot ceiling'", "'exact27 calls and original SSA slot ceiling'")
change("HERE/'component/source_check.py'", "HERE/'reshape/source_check.py'",2)
change("str(HERE/'component')", "str(HERE/'reshape')")
needle="  for path,row in list(ledger.items()):read(Path(path),row,row['mode'])"
insert="  KF=module(HERE/'fill/source_check.py','joint3837_complete_fill_selector_controls');fill_focus=KF.check()\n  need(fill_focus['status']=='PASS_COMPLETE_SOURCE_AND_SELECTOR_PARTITIONS_ONLY'and fill_focus['admit_partition']['cases']==20160 and fill_focus['metadata_partition']['cases']==2560 and len(fill_focus['negative_controls'])==7,'complete fill predicates and seven controls')\n  save(out/'fill-focused-source-report.json',fill_focus)\n"
change(needle,insert+needle)
change("schema='heptatorch.f64.untracked-reshape113.complete-source.v1'", "schema='heptatorch.joint3837.fill-and-reshape.complete-source.v1'")
change("functions=3836,changed_functions=['to_command'],unchanged_functions=3835", "functions=3837,changed_functions=graft['changed_functions'],added_functions=graft['added_functions'],unchanged_functions=3834,whole_component_projections=graft['both_component_projections_whole_equal'],fill_source=graft['fill_source'],reshape_source=graft['reshape_source'],fill_focused_source=pin((out/'fill-focused-source-report.json').read_bytes())")
derived,d=inverse(s,ed);write(P/'basis-source-stage.py',s.encode());write(P/'source_stage.py',derived.encode());write(P/'source-stage-inverse.json',(json.dumps(d,sort_keys=True,indent=2)+'\n').encode())
s=(old/'guard.py').read_text();ed=[dict(before='heptatorch.f64.untracked-reshape113.supervised-source.v1',after='heptatorch.joint3837.fill-and-reshape.supervised-source.v1'),dict(before='source["functions"]==3836',after='source["functions"]==3837 and source["whole_component_projections"]')]
derived,d=inverse(s,ed);write(P/'basis-guard.py',s.encode());write(P/'guard.py',derived.encode());write(P/'guard-inverse.json',(json.dumps(d,sort_keys=True,indent=2)+'\n').encode())
rows=[]
for f in sorted(P.rglob('*')):
 if not f.is_file():continue
 b=f.read_bytes();f.chmod(0o644)
 if f.suffix=='.py':ast.parse(b)
 rows.append(dict(path=f.relative_to(P).as_posix(),**pin(b),mode=420))
write(P/'stage-lock.json',(json.dumps(dict(schema='heptatorch.joint3837.source-stage-lock.v1',files=rows),indent=2)+'\n').encode())
helps=[]
for name in ('guard.py','source_stage.py','compose.py','fill/graft.py','reshape/graft.py'):
 p=subprocess.run([sys.executable,'-I','-S','-B',str(P/name),'--help'],capture_output=True,timeout=30);assert p.returncode==0 and not p.stderr,(name,p.stderr);helps.append(dict(path=name,returncode=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr)))
report=dict(status='PASS_CLOSED_STAGE_SYNTAX_FULL_DRIVER_INVERSES_AND_FIVE_REAL_HELP',files=rows,helps=helps,native_executed=False,Torch_executed=False,whole_source_executed=False)
write(O/'preflight.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
oldstage=ast.parse((R/'reshape113-whole-source-v1/stage-and-run.py').read_bytes());footer=(R/'reshape113-whole-source-v1/stage-and-run.py').read_text().split('def need(v,m):',1)[1]
files=[dict(path=f.relative_to(P).as_posix(),**pin(f.read_bytes()),mode=420,base64=base64.b64encode(f.read_bytes()).decode())for f in sorted(P.rglob('*'))if f.is_file()]
bootstrap='#!/usr/bin/env python3\n"""Materialize the frozen joint3837 source stage; all parent inputs stay read-only."""\nimport base64,hashlib,json,os,sys\nfrom pathlib import Path\nROOT=Path("/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v1")\nFILES='+json.dumps(files,separators=(',',':'))+'\ndef need(v,m):'+footer
ast.parse(bootstrap);write(O/'stage-and-run.py',bootstrap.encode());print(json.dumps(dict(stage_files=len(files),bootstrap=pin(bootstrap.encode()),stage_lock=pin((P/'stage-lock.json').read_bytes()),preflight=pin((O/'preflight.json').read_bytes()))))
