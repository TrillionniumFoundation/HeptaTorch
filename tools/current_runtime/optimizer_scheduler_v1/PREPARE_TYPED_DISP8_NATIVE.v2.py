#!/usr/bin/env python3
"""Bind the independently tested typed StepLR source to the fixed disp8 producer.

No compiler, linker, source VM, Torch or application is executed here.
"""
import hashlib,json,os,re,resource,signal,sys,time,types
from pathlib import Path
sys.dont_write_bytecode=True
B=Path('/workspace/library-files/heptatorch-execution-cp175')
W=B/'owner/optimizer-scheduler-v1'
P=W/'actual-source-v5/result/package'
EP=W/'actual-source-v5/result/ENTRY.py'
D=B/'source/frame-disp8-compiler-v1'
O=W/'compact-native-v2'
PROFILE={'bytes': 42977, 'sha256': '050552154f41f8503ed20be3449edeaedc59172aa15677d3c129d25d259de174'}
ENTRY={'bytes': 11421, 'sha256': '0897110a6ebb41c734b9aea18341fce6aa7624f83517069d44789f94e3b029f4'}
SOURCE={'bytes': 16159028, 'sha256': '20a0762a0b21fbe0dced200d24cec87e1a5904603a0379915730e41c3cbc2438'}
COMPILER={'bytes':704512,'sha256':'4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337'}
BUILDER={'bytes':18797,'sha256':'e918a00a34f8c20adb8fad2756ec825d3c7264d35f6bd06b0561c2af5488be59'}
ORIGINAL_CONTROL={'bytes':12284,'sha256':'0a4c284a93b1c60faf823a40f631c567c24cb03b99b7f0ab68695bb845196191'}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,w):
 b=p.read_bytes();assert pin(b)==w;return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush()
 assert p.read_bytes()==b
 return {'path':str(p),**pin(b),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time();assert not O.exists();O.mkdir()
 eb=read(EP,ENTRY);E=module(eb,EP,'exact_typed_original_entry');assert E.EXPECTED_PROFILE==PROFILE
 ctx=E.load(P);before=E.check(ctx);p=ctx['profile'];old=ctx['data'];assert pin(old['source82/tools/current_runtime/source/runtime.hepta'])==SOURCE
 assert p['source_counts']=={'blocks':45165,'functions':4648,'instructions':214039,'units_planned':64}
 builder=read(D/'runtime-controls-v1/DISP8_BUILD.py',BUILDER);bp=p['builder']['path'];bb=old[bp]
 a=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n';z=b'COMPILER = "4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"\n'
 assert bb.count(a)==builder.count(z)==1 and bb.replace(a,z)==builder and builder.replace(z,a)==bb
 compiler=read(D/'native-bootstrap-v1/products/disp8-generation-2-compiler',COMPILER)
 linkerpath=B/'integration38b5-mov32-v1/toolchain/stack-linker-session';linker=read(linkerpath,p['toolchain']['linker'])
 new=json.loads(old['PROFILE.json']);new['toolchain']['compiler']=COMPILER;new['builder']['sha256']=BUILDER['sha256'];pb=enc(new)
 inverse=json.loads(pb);inverse['toolchain']['compiler']=p['toolchain']['compiler'];inverse['builder']['sha256']=p['builder']['sha256'];assert enc(inverse)==enc(p)
 package=O/'prepared/package';rows={}
 for name,body in old.items():rows[name]=put(package/name,pb if name=='PROFILE.json'else builder if name==bp else body)
 assert len(rows)==113
 assert [n for n in rows if (package/n).read_bytes()!=old[n]]==['PROFILE.json',bp]
 oldline=b'EXPECTED_PROFILE = '+json.dumps(PROFILE,separators=(',',':')).encode()
 newline=b'EXPECTED_PROFILE = '+json.dumps(pin(pb),separators=(',',':')).encode()
 assert eb.count(oldline)==1;nb=eb.replace(oldline,newline);assert nb.replace(newline,oldline)==eb
 entrypath=O/'prepared/ENTRY.py';er=put(entrypath,nb);N=module(nb,entrypath,'new_compact_entry');nc=N.load(package);after=N.check(nc)
 assert after['source']==before['source'] and after['original14_limits']==before['original14_limits']
 for name,body in [('stack-module-compiler',compiler),('stack-linker-session',linker)]:q=O/'toolchain'/name;put(q,body);q.chmod(0o700)
 controlpath=D/'runtime-controls-v1/ORIGINAL_E157_LOCAL65.py';cb=read(controlpath,ORIGINAL_CONTROL);text=cb.decode();edits=[]
 def replace(a,b,count=1):
  nonlocal text
  assert text.count(a)==count,(a,text.count(a));text=text.replace(a,b);edits.append({'before':a,'after':b,'occurrences':count})
 replace('PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package")','PACKAGE=Path('+json.dumps(str(package))+')')
 replace('TOOLS=Path("/workspace/library-files/heptatorch-execution-cp175/integration38b5-mov32-v1/toolchain")','TOOLS=Path('+json.dumps(str(O/'toolchain'))+')')
 replace('OUT=Path(__file__).resolve().parent/"nativee157e693-lowp-adam-rankn-local-v1"','OUT=Path(__file__).resolve().parent/"native20a0762a-typed-steplr-disp8-local-v1"')
 replace('EXPECTED_PROFILE={"bytes":38681,"sha256":"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8"}','EXPECTED_PROFILE='+json.dumps(pin(pb),separators=(',',':')))
 replace('SOURCE={"bytes":16107085,"sha256":"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"}','SOURCE='+json.dumps(SOURCE,separators=(',',':')))
 replace('{"blocks":45030,"functions":4634,"instructions":213070,"units_planned":64}',json.dumps(p['source_counts'],separators=(',',':')),2)
 replace('build["complete_core_bodies_matched"]==4634','build["complete_core_bodies_matched"]==4648')
 replace('exacte157e693 scoped-view-root low-precision Adam runtime','exact20a0762a typed StepLR runtime')
 replace('heptatorch.currente157e693-lowprecision-adam-rankn.new-local-original65-diagnostic.v1','heptatorch.current20a0762a-typed-steplr-disp8.new-local-original65-diagnostic.v1')
 inv=text
 for e in reversed(edits):assert inv.count(e['after'])==e['occurrences'];inv=inv.replace(e['after'],e['before'])
 assert inv.encode()==cb;compile(text,'RUN_TYPED_DISP8_LOCAL65.v1.py','exec')
 cr=put(O/'RUN_TYPED_DISP8_LOCAL65.v1.py',text.encode())
 relation=put(O/'COMPLETE_COMPILER_AND_CONTROL_RELATION.json',{'parent_profile_complete_utf8':old['PROFILE.json'].decode(),'new_profile_complete_utf8':pb.decode(),'builder_before_complete_utf8':bb.decode(),'builder_after_complete_utf8':builder.decode(),'builder_single_literal':[a.decode(),z.decode()],'entry_before_complete_utf8':eb.decode(),'entry_after_complete_utf8':nb.decode(),'entry_single_binding':[oldline.decode(),newline.decode()],'control_before_complete_utf8':cb.decode(),'control_after_complete_utf8':text,'control_edits':edits,'whole_inverses_equal':True,'changed_package_members':['PROFILE.json',bp],'all_other111_bodies_equal':True,'all110_source_bytes_equal':True,'original14_limits_unchanged':True})
 E.recheck(ctx);N.recheck(nc);assert read(controlpath,ORIGINAL_CONTROL)==cb and read(D/'native-bootstrap-v1/products/disp8-generation-2-compiler',COMPILER)==compiler
 report={'schema':'heptatorch.steplr.compact113-source-binding.v1','status':'PASS_COMPLETE113_COMPILER_BINDING_ONLY','native_Torch_VM_executed':False,'runtime_qualified':False,'hard_cgroup_qualification':False,'parent_source':before,'candidate_source':after,'all113':rows,'source':SOURCE,'compiler':COMPILER,'entry':er,'control':cr,'relation':relation,'elapsed_seconds':time.monotonic()-start,'CPU_seconds':time.process_time()-cpu,'limits':{'CPU':60,'wall':90,'AS':2147483648}}
 assert report['elapsed_seconds']<=90 and report['CPU_seconds']<=60
 r=put(O/'PREPARATION_REPORT.json',report);print(json.dumps({'status':report['status'],'report':r,'profile':rows['PROFILE.json'],'entry':er,'control':cr}),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
