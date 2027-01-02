#!/usr/bin/env python3
"""Read every paired control and exercise only the new instruction relation predicate."""
import ast,hashlib,json,os,struct,sys,zlib
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
D=B/"source/frame-disp8-compiler-v1"
C=Path(__file__).resolve().parent
OLD_CONTROLS=B/"precision/mov32-complete-machine-relation-v1/controls-v4"
OLD=B/"source/adam-lowp-rankn-e157e693-native65-machine64-v1/nativee157e693-lowp-adam-rankn-local-v1"
NEW=D/"runtime-e15765-v1/nativee157e693-disp8-local-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w):
 b=p.read_bytes();assert (len(b),hashlib.sha256(b).hexdigest())==tuple(w),(str(p),pin(b));return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return pin(b)
def literal(t,key):
 ns=[n for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id==key for x in n.targets)];assert len(ns)==1;return ast.literal_eval(ns[0].value)
def selected(raw,names,env):
 tree=ast.parse(raw);nodes=[]
 for name in names:
  ns=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name];assert len(ns)==1;nodes.extend(ns)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"whole-original-selected-functions","exec",dont_inherit=True),env)
def main():
 new=read(C/"READ_COMPLETE_DISP8_RELATION.py",(53959,"008888cb1ca9b125474042afb0b76d0fb87c4c2a546231cbdcc9805be4d608c5"))
 old=read(OLD_CONTROLS/"READ_COMPLETE_MOV32_RELATION.py",(52960,"b15d9a84467205ab1ff84cb37342bd2bd34d3d6a9a7bf32de9327f585b563acd"))
 supervisor=read(C/"RUN_READONLY_MACHINE_ONCE.py",(7373,"c2fb1ee16684cf0be83490890ce27d407adaa07c264311eb4c114e39b7e316f9"))
 relation_raw=read(C/"COMPLETE_PAIRED_READER_INVERSE.json",(135740,"3a97424b2815175b838ada4f9c05b8495b936a5563dae5125f0b826d4c5e160c"))
 relation=json.loads(relation_raw);assert relation["before_complete_utf8"].encode()==old and relation["after_complete_utf8"].encode()==new
 forward=old.decode()
 for row in relation["edits"]:assert forward.count(row["before"])==row["count"];forward=forward.replace(row["before"],row["after"])
 assert forward.encode()==new;reverse=new.decode()
 for row in reversed(relation["edits"]):assert reverse.count(row["after"])==row["count"];reverse=reverse.replace(row["after"],row["before"])
 assert reverse.encode()==old
 ot,nt=ast.parse(old),ast.parse(new)
 of={n.name:ast.dump(n,include_attributes=False)for n in ot.body if isinstance(n,ast.FunctionDef)};nf={n.name:ast.dump(n,include_attributes=False)for n in nt.body if isinstance(n,ast.FunctionDef)}
 assert set(nf)==set(of)|{"exact_disp8_equivalence"}
 changed=[name for name in of if of[name]!=nf[name]];assert changed==["compare_unit","bind_side","main"],changed
 assert literal(ot,"LIMITS")==literal(nt,"LIMITS")and literal(ot,"DEPENDENCIES")==literal(nt,"DEPENDENCIES")
 deps=literal(nt,"DEPENDENCIES");controls=[]
 for name,w in deps.items():
  body=read(OLD_CONTROLS/name,w);put(C/name,body);controls.append(dict(path=str(C/name),content=pin(body)))
 env={};selected(new,("need","instruction_operands","exact_disp8_equivalence"),env)
 decoder={};selected((C/"ORIGINAL_ABI3_DECODER.txt").read_bytes(),("stack_modrm_size","stack_instruction"),dict_env:=dict(readbuf=bytes,u64=int,byte=lambda b,i:b[i]));decoder=dict_env
 check=env["exact_disp8_equivalence"];tests=[]
 for op in(0x89,0x8b):
  for register in range(8):
   for displacement in range(-128,128):
    a=bytes((0x48,op,0x85+register*8))+struct.pack("<i",displacement)
    b=bytes((0x48,op,0x45+register*8,displacement&255))
    assert check(a,b)==displacement
    ai=decoder["stack_instruction"](a,0,len(a));bi=decoder["stack_instruction"](b,0,len(b));assert ai&255==7 and bi&255==4 and ai>>8==bi>>8
    for base in(0,1,127,128,(1<<63)-1,1<<63,(1<<64)-1):
     old_d=sum(a[3+i]<<(i*8)for i in range(4));old_d-=1<<32 if old_d&(1<<31)else 0
     new_d=b[3]-(256 if b[3]>=128 else 0);assert((base+old_d)&((1<<64)-1))==((base+new_d)&((1<<64)-1))
    tests.append(dict(old_hex=a.hex(),new_hex=b.hex(),opcode=op,register=register,signed_displacement=displacement,old_decoder=ai,new_decoder=bi))
 a=bytes.fromhex("488b8500000000");b=bytes.fromhex("488b4500")
 bad=[("old-truncated",a[:-1],b),("new-truncated",a,b[:-1]),("REX-new",a,b"\x49"+b[1:]),("opcode-new",a,b[:1]+b"\x8a"+b[2:]),("load-store-change",a,b[:1]+b"\x89"+b[2:]),("old-base",a[:2]+bytes([0x84])+a[3:],b),("new-base",a,b[:2]+bytes([0x46])+b[3:]),("new-register",a,b[:2]+bytes([0x4d])+b[3:]),("old-no-disp",a[:2]+bytes([0x05])+a[3:],b),("new-no-disp",a,b[:2]+bytes([0x05])+b[3:]),("positive-outside",a[:3]+struct.pack("<i",128),b[:3]+b"\x80"),("negative-outside",a[:3]+struct.pack("<i",-129),b[:3]+b"\x7f"),("value-changed",a,b[:3]+b"\x01"),("MOV32-substitution",bytes.fromhex("48b80100000000000000"),bytes.fromhex("b801000000")),("old-REX",b"\x49"+a[1:],b),("both-wrong-direction",a[:1]+b"\x8a"+a[2:],b[:1]+b"\x8a"+b[2:])]
 rejected=[]
 for name,a,b in bad:
  try:check(a,b)
  except AssertionError:rejected.append(dict(name=name,old_hex=a.hex(),new_hex=b.hex()))
  else:raise AssertionError("meaningful incorrect instruction accepted "+name)
 assert len(tests)==4096 and len(rejected)==16
 mf=read(D/"machine-e157-v1/controls/result/REPORT.json",(185021,"24c1dc5d6d73fd2da8d50f9eee9983ae9796f34704bf91749a133dbc38f2dc7f"));m=json.loads(mf)
 mt=read(D/"machine-e157-process-v1/TERMINAL.json",(895,"a55fb527cde3df8e40521c3175d639e1312a1046a8d6d7280fdefaa67c82ab8b"));terminal=json.loads(mt)
 assert m["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and m["units_decoded"]==64 and terminal["status"]=="PASS"and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["actual_resources_pass"]is True
 packed=read(Path(m["complete_machine_proof"]["compressed"]["path"]),(420699,"23d4399503ac3356964dd8cf06b360b44ff518cee8743cdbc7ad30851a5d23a0"))
 z=zlib.decompressobj();proof=z.decompress(packed,4172267);assert z.eof and not z.unused_data and not z.unconsumed_tail and(len(proof),hashlib.sha256(proof).hexdigest())==(4172266,"d6ae65937890393448ca997e75069ec819e4f9b20cc2dd4b12b9d647a00db0d3")
 fixture=dict(schema="heptatorch-disp8-paired-control-actual-precheck-v1",status="PASS_COMPLETE_INVERSES_AST_ORIGINAL_DEPENDENCIES_AND4096_ENCODING_CLASSES",whole_original_reader=pin(old),new_reader=pin(new),changed_original_function_ASTs=changed,new_function="exact_disp8_equivalence",all_other_original_function_ASTs_unchanged=True,original_dependencies=controls,valid_encoding_classes=tests,actual_negative_controls=rejected,source_and_all14caps_unchanged=True,whole_new_MACHINE_report=pin(mf),whole_new_MACHINE_terminal=pin(mt),complete_new_MACHINE_proof=pin(proof),native_or_VM_or_complete_paired_reader_executed=False)
 fp=put(C/"PREFLIGHT_REPORT.json",fixture)
 for name in("READ_COMPLETE_DISP8_RELATION.py","RUN_READONLY_MACHINE_ONCE.py","COMPLETE_PAIRED_READER_INVERSE.json","PREFLIGHT_REPORT.json"):
  body=(C/name).read_bytes();controls.append(dict(path=str(C/name),content=pin(body)))
 output=D/"paired-e157-process-v1";args=["--old-cold",str(OLD/"cold"),"--new-cold",str(NEW/"cold"),"--old-report",str(OLD/"REPORT.json"),"--new-report",str(NEW/"REPORT.json"),"--output",str(output/"result")]
 request=dict(schema="heptatorch-disp8-whole64-paired-reader-fixed-request-v1",worker=str(C/"READ_COMPLETE_DISP8_RELATION.py"),arguments=args,argv=[sys.executable,"-I","-S","-B",str(C/"READ_COMPLETE_DISP8_RELATION.py")]+args,controls=controls,output=str(output/"result"),limits=dict(wall=600,AS=4294967296,CPU=None,nice=19),read_only=True,native_execution=False)
 qp=put(C/"REQUEST.json",request);print(json.dumps(dict(status="PASS",preflight=fp,request=qp),sort_keys=True))
if __name__=="__main__":main()
