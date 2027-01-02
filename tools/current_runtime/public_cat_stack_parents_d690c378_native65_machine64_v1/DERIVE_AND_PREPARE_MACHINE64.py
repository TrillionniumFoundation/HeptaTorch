#!/usr/bin/env python3
import ast,hashlib,json,os,runpy,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
OLD=B/"source/public-cat-stack-rrelu-78728fdd-native65-machine64-v1"
ROOT=B/"source/public-cat-stack-parents-d690c378-native65-machine64-v1"
P=B/"precision/public-cat-stack-f32-v1/variable-parents-v3/complete113-v1"
N=Path("/tmp/heptatorch-public-cat-stack-parents-d690c378-native65-v1");HERE=ROOT/"machine-v1";C=HERE/"controls"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(b):return{k:v for k,v in pin(b).items()if k!="git_blob_sha"}
def put(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole saved inverse");return pin(b)
def fixed(p,size,sha):
 b=p.read_bytes();need(short(b)==dict(bytes=size,sha256=sha),"whole frozen basis "+str(p));return b
def main():
 C.mkdir(parents=True,exist_ok=False)
 pb=fixed(P/"package/PROFILE.json",44213,"cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a")
 profile=json.loads(pb);counts=dict(functions=4634,blocks=45035,instructions=213152,units_planned=64);need(profile["source_counts"]==counts,"new complete population")
 nr=fixed(N/"REPORT.json",218136,"63410a26a7646196c7574326a71849470a7076f7106a02e9522b989d32b95b12")
 br=fixed(N/"cold/build.json",110500,"d2020f7b2b3a04456b8477c55ac6fb83a8f14ca4f030616f2d13fd5f1126df29")
 image=fixed(N/"cold/heptatorch",16666624,"94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d")
 eraw=(P/"ENTRY.py").read_bytes();entry=types.ModuleType("_d690_complete_entry");entry.__file__=str(P/"ENTRY.py");exec(compile(eraw,entry.__file__,"exec"),entry.__dict__);ctx=entry.load(P/"package")
 bpath=P/"package/source82/tools/current_runtime/build.py";braw=fixed(bpath,18797,"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051")
 builder=types.ModuleType("_d690_actual_parser");builder.__file__=str(bpath);exec(compile(braw,str(bpath),"exec"),builder.__dict__)
 source=P/"package/source82/tools/current_runtime/source";manifest=json.loads((source/"manifest.json").read_bytes());imported=0
 for row in manifest["units"]:
  b=(source/row["path"]).read_bytes();need(pin(b)["sha256"]==row["sha256"],"entire actual unit");parsed=builder.parse_source(b,unit=True);imported+=sum(x.decode()in parsed["imports"]for x in builder.CALL.findall(b))
 before=fixed(OLD/"machine-v1/controls/ORIGINAL_MOV32_LOCAL_MACHINE64.py",15994,"f2e4dec00ee751783420c8b0b804e72fcc4fbcde28fd545196cf75320cf82c61")
 text=before.decode();edits=[]
 def change(a,b,n=1):
  nonlocal text
  need(text.count(a)==n,"exact counted entire edit");edits.append(dict(before=a,after=b,count=n));text=text.replace(a,b)
 def assign(name,expr):
  nodes=[n for n in ast.parse(text).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name];need(len(nodes)==1,"unique assigned role")
  change(ast.get_source_segment(text,nodes[0]),name+"="+expr)
 for key,value in (("PACKAGE","Path("+repr(str(P/"package"))+")"),("BUILD_ROOT","Path("+repr(str(N))+")"),("EXPECTED_PROFILE",repr(short(pb))),("EXPECTED_REPORT",repr(short(nr))),("EXPECTED_BUILD",repr(short(br))),("EXPECTED_IMAGE",repr(short(image))),("EXPECTED_ENTRY",repr(short(eraw))),("EXPECTED_COUNTS",repr(dict(functions=4634,blocks=45035,instructions=213152,external_calls=imported,unit_count=64)))):assign(key,value)
 change('{"functions":4634,"blocks":45030,"instructions":213070,"units_planned":64}',json.dumps(counts,separators=(",",":")))
 count=text.count("newe157e693lowpadamrankn");change("newe157e693lowpadamrankn","newd690c378publiccatstackparents",count)
 change("heptatorch.currente157e693-lowprecision-adam-rankn.new-local-original65-diagnostic.v1","heptatorch.currentd690c378-public-cat-stack-parents.new-local-original65-diagnostic.v1")
 reverse=text
 for e in reversed(edits):
  need(reverse.count(e["after"])==e["count"],"entire inverse count");reverse=reverse.replace(e["after"],e["before"])
 need(reverse.encode()==before,"entire old adapter exact inverse")
 after=text.encode();rel=dict(schema="heptatorch.currentd690c378.machine64-whole-controller-binding-inverse.v1",before=pin(before),after=pin(after),before_complete_utf8=before.decode(),after_complete_utf8=text,edits=edits,entire_forward_inverse_equal=True)
 put(C/"ORIGINAL_MOV32_LOCAL_MACHINE64.py",before);put(C/"RUN_MACHINE64_LOCAL.py",after);put(C/"COMPLETE_MACHINE_CONTROLLER_INVERSE.json",rel);put(C/"ENTRY.py",eraw)
 for name,size,sha in (("ORIGINAL_MACHINE64_CONTROLLER.py",43046,"c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345"),("ORIGINAL_SUPERVISED65.py",21943,"127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8"),("CHECK_COMPLETE_ORIGINAL_HEADER.py",24974,"039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c")):put(C/name,fixed(OLD/"machine-v1/controls"/name,size,sha))
 wrapper=fixed(OLD/"machine-v1/RUN_MACHINE_ONCE.py",4173,"c4ee7e7f8b9ed0a333cde27a609f0b614307cc06f8777aec1da3b294d2ab1dd5");put(HERE/"RUN_MACHINE_ONCE.py",wrapper)
 template=fixed(OLD/"machine-v1/PREPARE_COMPLETE_BINDINGS.v2.py",9624,"bcbbabf0d55bcda117a7902f36c70736c9efe10ff5c59d0523159bc973050831")
 preparer=template.decode();pedits=[]
 def pchange(a,b,n=1):
  nonlocal preparer
  need(preparer.count(a)==n,"exact source preparer edit");pedits.append(dict(before=a,after=b,count=n));preparer=preparer.replace(a,b)
 node=[n for n in ast.parse(preparer).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="FIXED"for t in n.targets)][0]
 table={p.name:[len((b:=p.read_bytes())),pin(b)["sha256"]]for p in C.iterdir()if p.is_file()}
 pchange(ast.get_source_segment(preparer,node),"FIXED={k:tuple(v)for k,v in "+repr(table)+".items()}")
 pchange('precision/public-cat-stack-f32-v1/complete113-v3/package','precision/public-cat-stack-f32-v1/variable-parents-v3/complete113-v1/package')
 pchange('N=HERE.parent/"native78728fdd-public-cat-stack-rrelu-local-v1"','N=Path("/tmp/heptatorch-public-cat-stack-parents-d690c378-native65-v1")')
 pchange("functions=4634,blocks=45030,instructions=213096","functions=4634,blocks=45035,instructions=213152",2)
 pchange('(16108734,"78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b")','(16112131,"d690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1")')
 pchange("heptatorch.current78728fdd-public-cat-stack-rrelu.new-local-original65-diagnostic.v1","heptatorch.currentd690c378-public-cat-stack-parents.new-local-original65-diagnostic.v1")
 pchange("imported==27263","imported=="+str(imported))
 pchange("Bind the completed 78728fdd original65","Bind the completed d690c378 original65")
 pchange("heptatorch.current78728fdd.machine64-preparation.v1","heptatorch.currentd690c378.machine64-preparation.v1")
 pchange("_current78728","_currentd690",preparer.count("_current78728"))
 original=preparer
 for e in reversed(pedits):need(original.count(e["after"])==e["count"],"whole preparer inverse count");original=original.replace(e["after"],e["before"])
 need(original.encode()==template,"whole original preparer inverse")
 put(HERE/"ORIGINAL_PREPARE_COMPLETE_BINDINGS.v2.py",template);put(HERE/"PREPARE_COMPLETE_BINDINGS.py",preparer.encode());put(HERE/"COMPLETE_PREPARATION_BINDING_INVERSE.json",dict(before=pin(template),after=pin(preparer.encode()),before_complete_utf8=template.decode(),after_complete_utf8=preparer,edits=pedits,entire_inverse_equal=True,expected_imported_calls=imported))
 entry.recheck(ctx);runpy.run_path(str(HERE/"PREPARE_COMPLETE_BINDINGS.py"),run_name="__main__")
if __name__=="__main__":main()
