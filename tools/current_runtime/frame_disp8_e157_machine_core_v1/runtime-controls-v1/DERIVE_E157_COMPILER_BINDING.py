#!/usr/bin/env python3
"""Derive a compiler-only complete113 candidate and original65 controller on exact e157 source."""
import ast,hashlib,json,re
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'source/frame-disp8-compiler-v1'
C=D/'runtime-controls-v1'
P=B/'owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result'
N=B/'source/adam-lowp-rankn-e157e693-native65-machine64-v1'
COMPILER={'bytes':704512,'sha256':'4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def short(b):return {k:v for k,v in pin(b).items()if k!='git_blob_sha'}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 with (C/n).open('xb')as f:assert f.write(b)==len(b)
 assert (C/n).read_bytes()==b;return pin(b)
def main():
 C.mkdir(parents=True,exist_ok=True);results={}
 original=(N/'RUN_LOWP_RANKN_NATIVE65_ONCE.py').read_bytes()
 assert short(original)=={'bytes':12284,'sha256':'0a4c284a93b1c60faf823a40f631c567c24cb03b99b7f0ab68695bb845196191'}
 results['ORIGINAL_E157_LOCAL65.py']=put('ORIGINAL_E157_LOCAL65.py',original)
 oldprofile=(P/'package/PROFILE.json').read_bytes()
 assert short(oldprofile)=={'bytes':38681,'sha256':'7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8'}
 profile=json.loads(oldprofile)
 assert profile['source_counts']=={'functions':4634,'blocks':45030,'instructions':213070,'units_planned':64} and profile['expected_native_sha256']is None and profile['runtime_qualified']is False
 builder=(P/'package'/profile['builder']['path']).read_bytes()
 assert short(builder)=={k:profile['builder'][k]for k in('bytes','sha256')}
 a=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
 z=b'COMPILER = "4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"\n'
 assert builder.count(a)==1;newbuilder=builder.replace(a,z);assert newbuilder.replace(z,a)==builder and len(newbuilder)==18797
 candidate=json.loads(oldprofile);candidate['toolchain']['compiler']=COMPILER;candidate['builder']['sha256']=short(newbuilder)['sha256']
 newprofile=enc(candidate);trial=json.loads(newprofile);trial['toolchain']['compiler']=profile['toolchain']['compiler'];trial['builder']['sha256']=profile['builder']['sha256'];assert enc(trial)==enc(profile)
 results['DISP8_BUILD.py']=put('DISP8_BUILD.py',newbuilder);results['DISP8_PROFILE.json']=put('DISP8_PROFILE.json',newprofile)
 basis=(P/'package/source82/tools/current_runtime/build.py').read_bytes()
 ca=b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
 la=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
 lz=b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
 assert basis.count(ca)==basis.count(la)==1 and basis.replace(ca,z).replace(la,lz)==newbuilder
 assert newbuilder.replace(z,ca).replace(lz,la)==basis
 results['COMPLETE_TWO_CONSTANT_BUILDER_RELATION.json']=put('COMPLETE_TWO_CONSTANT_BUILDER_RELATION.json',enc({'source82_before':pin(basis),'actual_after':pin(newbuilder),'before_complete_utf8':basis.decode(),'after_complete_utf8':newbuilder.decode(),'edits':[{'before':ca.decode(),'after':z.decode(),'occurrences':1},{'before':la.decode(),'after':lz.decode(),'occurrences':1}],'full_forward_reverse':True,'other_bytes_and_all_original_algorithms_unchanged':True}))
 old=(B/'source/compact-constant-emitter-v1/controls/PREPARE_LOCAL_COMPILER_BINDING.py').read_text()
 assert short(old.encode())=={'bytes':4165,'sha256':'f8577c54314ce2622cbc272361b034ba5ca7b2d8dac261a84b7769f775cf16fe'}
 new=old;steps=[]
 def edit(x,y):
  nonlocal new
  count=new.count(x);assert count>0 and x!=y,(x,y);new=new.replace(x,y);steps.append({'before':x,'after':y,'occurrences':count})
 edit('R=Path(__file__).resolve().parent.parent','R=Path('+repr(str(D))+')')
 edit('O=R/"local-compiler-binding-v1"','O=R/"runtime-e157-binding-v1"')
 edit('controls/ORIGINAL_88F4_LOCAL65.py','runtime-controls-v1/ORIGINAL_E157_LOCAL65.py')
 edit('{"bytes":12301,"sha256":"0dbc1af4af151bf832d75076356007135f03a6936b3fdbde842f3196bc89341f"}',json.dumps(short(original),separators=(',',':')))
 edit('controls/MOV32_BUILD.py','runtime-controls-v1/DISP8_BUILD.py')
 edit('{"bytes":18797,"sha256":"6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251"}',json.dumps(short(newbuilder),separators=(',',':')))
 edit('controls/MOV32_PROFILE.json','runtime-controls-v1/DISP8_PROFILE.json')
 edit('{"bytes":107174,"sha256":"49cf760a608045baf84f4b1550619c9d537a9b3145dda75cd063a55b9bde0da9"}',json.dumps(short(newprofile),separators=(',',':')))
 oldline=next(l for l in new.splitlines()if l.startswith('a=b'));edit(oldline,'a='+repr(a))
 oldline=next(l for l in new.splitlines()if l.startswith('z=b'));edit(oldline,'z='+repr(z))
 edit('native-bootstrap-v1/products/mov32-generation-2-compiler','native-bootstrap-v1/products/disp8-generation-2-compiler')
 edit('{"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"}',json.dumps(COMPILER,separators=(',',':')))
 edit('summary["complete_core_bodies_matched"]==4540','summary["complete_core_bodies_matched"]==4634')
 edit('heptatorch.mov32.local-complete113-preparation.v1','heptatorch.disp8.e157-local-complete113-preparation.v1')
 inserted='bootstrap,bootstrap_entity=E.read(R/"native-bootstrap-v1/REPORT.json",{"bytes":48076,"sha256":"601f969aa872220ebf8a83a9f816b57976e6712530af0d0b6d8728cce8a10d08"})\nbj=json.loads(bootstrap);assert bj["status"]=="PASS_NATIVE_MOV32_DISP8_BOOTSTRAP_COMPONENT" and bj["actual_native_processes"]==17 and bj["self_hosted_generation1_equals_generation2"]is True and bj["all_fixed_inputs_physically_unchanged"]is True\nassert bj["all_actual_CPU_seconds_including_parent"]<=600 and bj["elapsed_seconds"]<=600 and bj["RLIMIT_AS_bytes"]==4294967296\nassert all(x["status"]=="PASS" and x["wait_returned"]is True and x["stdout_EOF"]is True and x["stderr_EOF"]is True and x["actual_resource_pass"]is True and x["process_group_observed_absent"]is True and x["total_CPU_seconds"]<=60 and x["elapsed_seconds"]<=60 for x in bj["processes"])\nassert {k:bj["new_compiler"][k]for k in("bytes","sha256")}=='+repr(COMPILER)+'\n'
 edit('parent,watched=E.inspect_inputs();',inserted+'parent,watched=E.inspect_inputs();')
 edit('for w in rows.values():assert E.read(Path(w["path"]),w)[1]==w','for w in rows.values():assert E.read(Path(w["path"]),w)[1]==w\nassert E.read(Path(bootstrap_entity["path"]),bootstrap_entity)[1]==bootstrap_entity')
 edit('"compiler_original":cp,','"compiler_original":cp,"actual_bootstrap_report":bootstrap_entity,')
 trial=new
 for s in reversed(steps):assert trial.count(s['after'])==s['occurrences'];trial=trial.replace(s['after'],s['before'])
 assert trial==old;ast.parse(new)
 results['PREPARE_DISP8_E157_COMPLETE113.py']=put('PREPARE_DISP8_E157_COMPLETE113.py',new.encode())
 results['COMPLETE_PREPARER_CONTROLLER_INVERSE.json']=put('COMPLETE_PREPARER_CONTROLLER_INVERSE.json',enc({'before':pin(old.encode()),'after':pin(new.encode()),'before_complete_utf8':old,'after_complete_utf8':new,'edits':steps,'whole_forward_reverse':True,'all111_nonbinding_package_files_unchanged':True,'original64_source_gate_and14_caps_preserved':True,'native_executed':False}))
 entry=(P/'ENTRY.py').read_bytes();assert short(entry)=={'bytes':11421,'sha256':'63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda'}
 pattern=next(l for l in entry.splitlines(keepends=True)if l.startswith(b'EXPECTED_PROFILE = '))
 replacement=b'EXPECTED_PROFILE = '+json.dumps(short(newprofile),separators=(',',':')).encode()+b'\n'
 newentry=entry.replace(pattern,replacement);assert entry.count(pattern)==1 and newentry.replace(replacement,pattern)==entry
 results['ENTRY.py']=put('ENTRY.py',newentry)
 results['COMPLETE_ENTRY_BINDING_INVERSE.json']=put('COMPLETE_ENTRY_BINDING_INVERSE.json',enc({'before':pin(entry),'after':pin(newentry),'before_complete_utf8':entry.decode(),'after_complete_utf8':newentry.decode(),'before_line':pattern.decode(),'after_line':replacement.decode(),'only_expected_profile_literal_changed':True,'full_forward_reverse':True}))
 relation={'schema':'heptatorch.disp8.e157.prepared-bindings.v1','files':results,'parent_profile':pin(oldprofile),'new_profile':pin(newprofile),'compiler':COMPILER,'runtime_source_unchanged':True,'source_counts':profile['source_counts'],'original14_limits':profile['original14_limits'],'native_started':False,'whole_pytorch_rewrite_complete':False}
 put('PREPARED_BINDINGS.json',enc(relation));print(json.dumps(relation,sort_keys=True))
if __name__=='__main__':main()
