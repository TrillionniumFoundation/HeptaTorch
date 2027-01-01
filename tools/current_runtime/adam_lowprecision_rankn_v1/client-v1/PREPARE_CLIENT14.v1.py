#!/usr/bin/env python3
"""Derive one isolated client14 gate candidate; all tensor arithmetic remains HIA."""
import argparse,ast,hashlib,json,os,resource,signal,time
from pathlib import Path
PARENT={"__init__.py":{"bytes":3133,"git_blob_sha":"bcc030f703d54f80771648ed08cac1b700e0f840","sha256":"c6ce783c5682a95c8242123d61b943da3fd5523e564659b5808995088ba1dbb6"},"_functional.py":{"bytes":57526,"git_blob_sha":"a791176bc267a94d163c2d09b3facb1f6a9c6729","sha256":"b83dd0fcb255823fda965a8c9a579928b2b9cb0dfb30e42371944c89fcc8024e"},"_functional_binary.py":{"bytes":7180,"git_blob_sha":"7e650fc9cf59f8c2d4a67190d5cc6dc9c30311de","sha256":"4305fa3d933ccbde247557fc9891ecf5effdda21144f94c3b33068d86b8053ed"},"_functional_complex.py":{"bytes":268,"git_blob_sha":"42bd25fe42a686ba0227b9e52d700283e67512b7","sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"_functional_ops.py":{"bytes":2411,"git_blob_sha":"1c7054da72e788e47ad4d138409ea61278f81737","sha256":"4da20906dc5e7319d63844799efb47ac5c00e677bb90b24c4637e61f484787c1"},"_functional_partition.py":{"bytes":9086,"git_blob_sha":"11bb36134d9affab334c7e3965add88bfba4702d","sha256":"82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"},"_functional_selection.py":{"bytes":733,"git_blob_sha":"ea4df2b900530e54069ed24039d9c033a3487f68","sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"_grad_mode.py":{"bytes":3980,"git_blob_sha":"a6002b6d68be32c868acb140fa27bcf0741aa4a4","sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"_hooks.py":{"bytes":1834,"git_blob_sha":"8dfe4a180fe653e78dff0f0116c9e2231dbb0f64","sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"_native.py":{"bytes":18709,"git_blob_sha":"a4927ba9838ef325993c07aa210ad67b6b4505ce","sha256":"4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026"},"_rankn.py":{"bytes":6812,"git_blob_sha":"d6431db38d62ee9cd841c9787999f1d458302ac2","sha256":"8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919"},"_tensor.py":{"bytes":199374,"git_blob_sha":"cb0c36815945ff34a13670516a02559904b14315","sha256":"05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"},"nn.py":{"bytes":90407,"git_blob_sha":"be29a83556723618069ce3bcd8e33e16fb3d994e","sha256":"6a285a974788b705847b8ef38465a5194a38e4195b3d07617ee69f9f337a4777"},"optim.py":{"bytes":77788,"git_blob_sha":"47a3ad24377e908d97197b10a857e075828fb8ce","sha256":"821a8bbe14f31c730d0312972ca4844ebe7356ed5ee9bb68209f664414aaa3c8"}}
EDITS=[{"before":"    This interface exposes CPU F32/F64 rank-0..64 and Half/BFloat16 rank-0..4 parameters\n","after":"    This interface exposes CPU Half/BFloat16/F32/F64 rank-0..64 parameters\n"},{"before":"        if metadata.dtype in (float16, bfloat16) and len(metadata.shape) > 4:\n            raise NotImplementedError(\"native Half/BFloat16 Adam currently exposes rank-0..4 parameters\")\n","after":""}]
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def read(p):
    with p.open("rb") as f:
        a=os.fstat(f.fileno());b=f.read();need(f.read()==b"","EOF");z=os.fstat(f.fileno())
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(z)==fields(p.stat()),"stable complete read")
    return b
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:need(f.write(b)==len(b),"complete write")
    need(read(p)==b,"complete close/readback")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("15-second pure client derivation")));signal.alarm(15)
    start=time.monotonic();cpu=time.process_time();need(not a.output.exists(),"new output");a.output.mkdir(parents=True)
    src=a.parent/"heptatorch";need({x.name for x in src.glob("*.py")}==set(PARENT) and len(PARENT)==14,"all fourteen parent modules")
    before={n:read(src/n) for n in PARENT}
    for n,b in before.items():need(pin(b)==PARENT[n],"whole fixed parent "+n);ast.parse(b,filename=n)
    old=before["optim.py"].decode();new=old;relations=[]
    for e in EDITS:
        need(new.count(e["before"])==1,"unique full edit")
        start_at=new.index(e["before"]);new=new[:start_at]+e["after"]+new[start_at+len(e["before"]):]
        relations.append({**e,"offset":start_at})
    inverse=new
    for e in reversed(relations):
        p=e["offset"];need(inverse[p:p+len(e["after"])]==e["after"],"exact inverse slice")
        inverse=inverse[:p]+e["before"]+inverse[p+len(e["after"]):]
    need(inverse==old,"whole optim inverse")
    after={**before,"optim.py":new.encode()};trees={n:ast.parse(b,filename=n) for n,b in after.items()}
    prior=ast.parse(old)
    for name in ("SGD","RMSprop","Adagrad","AdamW"):
        ob=next(x for x in prior.body if isinstance(x,ast.ClassDef) and x.name==name)
        nb=next(x for x in trees["optim.py"].body if isinstance(x,ast.ClassDef) and x.name==name)
        need(ast.dump(ob,include_attributes=False)==ast.dump(nb,include_attributes=False),"complete unchanged class "+name)
    for n,b in after.items():put(a.output/"client"/"heptatorch"/n,b)
    manifest={n:pin(b) for n,b in sorted(after.items())};put(a.output/"CLIENT14_MANIFEST.json",enc(manifest))
    put(a.output/"PARENT_CLIENT14_MANIFEST.json",enc(PARENT))
    relation={"schema":"heptatorch.adam-lowp-rankn.client14-full-inverse.v1","before":old,"after":new,"edits":relations,"whole_module_inverse_equal":True,"all13_other_modules_identical":True,"parent":PARENT,"candidate":manifest,"execution":"AST/source derivation only; no native or VM import"}
    put(a.output/"COMPLETE_CLIENT_RELATION.json",enc(relation))
    for n,b in before.items():need(read(src/n)==b,"all parent modules remain unchanged")
    report={"schema":"heptatorch.adam-lowp-rankn.client-source.v1","status":"PASS_SOURCE_AST_ONLY","files":14,"changed_files":["optim.py"],"full_text_edits":2,"other13_identical":True,"SGD_RMSprop_Adagrad_AdamW_class_bodies_unchanged":True,"Adam_numeric_and_state_protocol_code_unchanged":True,"optim_before":pin(before["optim.py"]),"optim_after":pin(after["optim.py"]),"candidate_manifest":pin(read(a.output/"CLIENT14_MANIFEST.json")),"complete_relation":pin(read(a.output/"COMPLETE_CLIENT_RELATION.json")),"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":10,"wall":15,"AS":268435456},"new_HIA_runtime_required":"bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b","native_executed":False,"model_executed":False,"old_image_qualification_inherited":False}
    put(a.output/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
