#!/usr/bin/env python3
"""Bind a completed d690 build to the unchanged fixed16 public comparison."""
import argparse,ast,hashlib,json,re
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/precision/public-cat-stack-f32-v1')
OLD=D/'variable-parents-v2';O=D/'variable-parents-v3'
RUNTIME='d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1'
PROFILE='cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only write')
 need(p.read_bytes()==b,'whole output readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in('native','machine-report','machine-terminal'):ap.add_argument('--'+k,type=Path,required=True)
 q=ap.parse_args();nr=(q.native/'REPORT.json').read_bytes();br=(q.native/'cold/build.json').read_bytes();ir=(q.native/'cold/heptatorch').read_bytes();mr=q.machine_report.read_bytes();mt=q.machine_terminal.read_bytes();n,b,m,t=map(json.loads,[nr,br,mr,mt])
 need(n['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'and n['exit_code']==0 and n['stdout_EOF']is True and n['stderr_EOF']is True and n['whole_inputs_after_equal']is True,'actual complete new65')
 need(b['status']=='PASS_NATIVE_BUILD_ONLY'and b['source_sha256']==RUNTIME and b['functions']==4634 and b['blocks']==45035 and b['instructions']==213152 and b['units_planned']==64 and len(b['processes'])==65,'new complete population')
 need(b['native_bytes']==len(ir)<=16777216 and b['native_sha256']==pin(ir)['sha256'],'actual image and original cap')
 need(m['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and t['status']=='PASS'and t['exit_code']==0 and t['stdout_EOF']is True and t['stderr_EOF']is True,'actual completed MACHINE terminal')
 need(m['native']['bytes']==len(ir)and m['native']['sha256']==pin(ir)['sha256']and Path(m['native']['path'])==q.native/'cold/heptatorch','MACHINE exact same image')
 need(m['original65']['bytes']==len(br)and m['original65']['sha256']==pin(br)['sha256']and Path(m['original65']['path'])==q.native/'cold/build.json','MACHINE exact same build')
 need(m['actual_local65_report']['bytes']==len(nr)and m['actual_local65_report']['sha256']==pin(nr)['sha256']and Path(m['actual_local65_report']['path'])==q.native/'REPORT.json','MACHINE exact same outer report')
 need(m['source_summary']['source_sha256']==RUNTIME and all(m['source_summary'][k]==b[k]for k in('functions','blocks','instructions','units_planned'))and m['units_decoded']==64,'complete MACHINE source identity')
 need(m['all14_limits_unchanged']is True and m['original14_limits']==b['limits']and m['all113_package_versions_rechecked']is True and m['all_inputs_unchanged']is True,'same complete original gates')
 out=O/'native-prepared-v1';out.mkdir(exist_ok=False);relations=[]
 def derive(name,changes):
  src=OLD/'native-prepared-v2'/name;raw=src.read_bytes();s=raw.decode();edits=[]
  for before,after in changes:
   if before==after:continue
   need(s.count(before)==1,'one exact binding fragment');z=s.replace(before,after);need(z.count(after)==1 and z.replace(after,before)==s,'whole immediate inverse');edits.append(dict(before=before,after=after));s=z
  reverse=s
  for e in reversed(edits):need(reverse.count(e['after'])==1,'unique inverse fragment');reverse=reverse.replace(e['after'],e['before'])
  need(reverse.encode()==raw,'complete control inverse');a=s.encode();ast.parse(a);compile(a,name,'exec');put(out/name,a);relations.append(dict(before_path=str(src),after_path=str(out/name),before=raw.decode(),after=s,before_pin=pin(raw),after_pin=pin(a),exact_edits=edits));return raw,a
 oldbinder=(OLD/'native-prepared-v2/READ_COMPLETE_NATIVE_BINDING.py').read_text();changes=[]
 vals={'PROFILE_PIN':(44213,PROFILE),'RUNTIME_PIN':(16112131,RUNTIME),'BUILD_PIN':(len(br),pin(br)['sha256']),'IMAGE_PIN':(len(ir),pin(ir)['sha256']),'NATIVE_REPORT_PIN':(len(nr),pin(nr)['sha256'])}
 for key,val in vals.items():changes.append((re.search(r'^'+key+r'=[^\n]+\n',oldbinder,re.M).group(0),key+'=('+str(val[0])+','+json.dumps(val[1])+')\n'))
 changes.extend([('blocks=45035,instructions=213151','blocks=45035,instructions=213152'),('Read completed99 variable-parent source113/native65 in full; no execution or new qualification.','Read completed d690 address-fixed source113/native65 in full; no execution or new qualification.')]);oldb,binder=derive('READ_COMPLETE_NATIVE_BINDING.py',changes)
 changes=[('New99 public variable-parent graph16; same numerical, source and terminal gates.','New d690 public variable-parent graph16; unchanged numerical, graph and terminal gates.'),('99e64d3b6f4fa49f0dd5dac390c635ac4fea54540704af701066a4aae551334b',RUNTIME),("==16112053,'fixed new99 source'","==16112131,'fixed newd690 source'"),('3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d',PROFILE),("==42287,'complete new99 profile'","==44213,'complete newd690 profile'"),('19975acb35b076f1ff4278172764381365ef3f152a41f8766662f4689b6744e5',pin(ir)['sha256']),("==16666624,'exact executed new99 image'","=="+str(len(ir))+",'exact executed newd690 image'"),('heptatorch.public-cat-stack.actual-native-variable-parent16.v1','heptatorch.public-cat-stack.actual-native-variable-parent16-address-space.v3')]
 oldw,worker=derive('CHECK_NATIVE_GRAPH16.py',changes)
 for name in ['JOIN_COMMON.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','RUN_GRAPH_ONCE.py','GRAPH_OBSERVATIONS.py','GRAPH_TRACE_AUDIT.py']:put(out/name,(OLD/'native-prepared-v2'/name).read_bytes())
 def functions(raw):
  s=raw.decode();return{n.name:ast.get_source_segment(s,n)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 oldf,newf=functions(oldw),functions(worker);need(set(oldf)==set(newf)and all(oldf[k]==newf[k]for k in oldf if k!='main'),'whole per-case algorithms/graphs/numerical comparisons/cleanup unchanged')
 cm=(O/'CLIENT14_MANIFEST.json').read_bytes();need(cm==(OLD/'CLIENT14_MANIFEST.json').read_bytes(),'all14 candidate client same manifest')
 for name,want in json.loads(cm).items():need(pin((O/'client/heptatorch'/name).read_bytes())==want,'whole unchanged candidate client '+name)
 result=dict(schema='heptatorch.public-cat-stack.address-space-native16.full-control-inverses.v3',files=relations,all_per_case_algorithms_byte_identical=True,all_six_support_controls_byte_identical=True,all14_client_files_byte_identical=True,original_fixed16_reference_and46_stages_unchanged=True,all_original90_120_150_2GiB_limits_unchanged=True,actual_native=dict(root=str(q.native),report=pin(nr),build=pin(br),image=pin(ir)),actual_MACHINE=dict(report_path=str(q.machine_report),report=pin(mr),terminal_path=str(q.machine_terminal),terminal=pin(mt)),new_native_execution=False,old99_78890_failure_not_reexecuted=True)
 put(O/'COMPLETE_NATIVE_CONTROL_RELATIONS.json',enc(result));print(json.dumps(dict(status='PASS_NEW_NATIVE_CONTROLS_AST_AND_EXACT_INVERSES_ONLY',reader=pin(binder),worker=pin(worker),relation=pin(enc(result))),sort_keys=True))
if __name__=='__main__':main()
