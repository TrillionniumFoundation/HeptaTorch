#!/usr/bin/env python3
"""Recover exact source bytes from immutable original ZIP parts, not old entities."""
import argparse,base64,hashlib,io,json,os,re,resource,signal,time,zipfile
from pathlib import Path
INDEX=(31218,"f729bcacdb3f95763217051c06c8f344472e556c6b2d9829407323cb7869fc30")
PARENT=(15746672,"577bfb1a88e76cf8246364745e6c7273f98ecf5e65da07c51e352e33339a13ec")
ORIGINAL=(15674964,"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd")
CANDIDATE=(15748233,"4a6788e2a7887f41c3a20b9c1af3bc4f66138af8cb0ba2e59aacf1cd05ed81a1")
HELPER=(1399,"509d3363a1ea17e1c63668c872ae2355648e597d888bb3918adc3397230f12df")
SELECTED={"r56_sgd_rankn_fill_v4":2,"r56_sgd_rankn_scale_tensor_v4":1,"r56_sgd_rankn_add_new_v4":2,"r56_sgd_rankn_add_tensor_v4":2}
def need(x,s):
    if not x:raise AssertionError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fixed(p,w):
    b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"fixed full "+str(p));return b
def enc(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.stat();return dict(device=s.st_dev,inode=s.st_ino,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"entire new physical file readback");return dict(path=p.name,**pin(b),new_physical=physical(p))
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in ("parts","helper","output"):ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));start=time.monotonic()
    st=os.statvfs(a.output.parent);free=st.f_bavail*st.f_frsize
    need(free>=83886080,"original-complete recovery requires eighty MiB before writing three runtimes")
    ib=fixed(a.parts/"INDEX.json",INDEX);idx=json.loads(ib);need(len(idx["parts"])==11 and idx["member_count"]==32,"complete original source capsule")
    chunks=[];offset=0;transport=[]
    for i,row in enumerate(idx["parts"]):
        p=a.parts/row["path"];before=physical(p);rb=p.read_bytes();after=physical(p);need(before==after and pin(rb)=={k:row[k] for k in ("bytes","sha256","git_blob_sha")},"whole source part")
        q=json.loads(rb);body=base64.b64decode(q["content_base64"],validate=True)
        need(q["index"]==i and q["offset"]==row["offset"]==offset and q["whole_ZIP"]==idx["ZIP"] and pin(body)==q["chunk"]==row["chunk"],"complete ordered part binding")
        chunks.append(body);offset+=len(body);transport.append(dict(path=row["path"],pin=pin(rb),new_physical=after))
    zb=b"".join(chunks);need(pin(zb)==idx["ZIP"],"whole original ZIP reconstructed")
    with zipfile.ZipFile(io.BytesIO(zb)) as z:
        names=z.namelist();need(len(names)==len(set(names))==32 and names==[r["path"] for r in idx["members"]],"full ordered original member census")
        for row in idx["members"]:
            b=z.read(row["path"]);need(pin(b)=={k:row[k] for k in ("bytes","sha256","git_blob_sha")} and z.getinfo(row["path"]).CRC==row["zip_crc32"],"all complete original CRC/SHA/Git/EOF")
        parent=z.read("runtime.candidate.hepta");functions=z.read("NEW_FUNCTIONS.hepta");rel=json.loads(z.read("FULL_RELATIONS.json"))
    need((len(parent),hashlib.sha256(parent).hexdigest())==PARENT,"entire original 4501 runtime")
    suffix=b"\n"+functions;need(parent.endswith(suffix),"entire original appended eighteen functions")
    pub=rel["public"];head=parent[:-len(suffix)]
    need(head.count(pub["after"].encode())==1,"complete public function inverse")
    old=head.replace(pub["after"].encode(),pub["before"].encode(),1)
    need((len(old),hashlib.sha256(old).hexdigest())==ORIGINAL,"entire exact 4483 original runtime")
    helper=fixed(a.helper,HELPER);candidate=parent;relations=[]
    pattern=re.compile(r'call\(([^)\n]+)\) \{"function":"r56_sgd_rankn_get_v4"\}')
    for name,count in SELECTED.items():
        source=next(r["after"] for r in rel["clones"] if r["candidate"]==name)
        hits=list(pattern.finditer(source));need(len(hits)==count,"exact seven replacements")
        after=source;edits=[]
        for h in hits:
            frm=h[0];to='call('+h[1]+',element_dtype) {"function":"r56_sgd_rankn_admitted_get_v4"}'
            need(after.count(frm)==1,"one exact element call");after=after.replace(frm,to,1);edits.append(dict(before=frm,after=to))
        inverse=after
        for e in reversed(edits):inverse=inverse.replace(e["after"],e["before"],1)
        need(inverse==source and candidate.count(source.encode())==1,"complete selected source inverse")
        candidate=candidate.replace(source.encode(),after.encode(),1)
        relations.append(dict(function=name,before=pin(source.encode()),after=pin(after.encode()),edits=edits))
    candidate+=b"\n"+helper
    need((len(candidate),hashlib.sha256(candidate).hexdigest())==CANDIDATE,"complete exact actual 4502 source bytes")
    need(len(re.findall(rb"^fn ",candidate,re.M))==4502,"all complete function declarations")
    a.output.mkdir(parents=True,exist_ok=False)
    files=[save(a.output/"ORIGINAL.runtime.hepta",old),save(a.output/"PARENT.runtime.hepta",parent),save(a.output/"CANDIDATE.runtime.hepta",candidate),save(a.output/"ORIGINAL_PARENT.zip",zb)]
    d=dict(schema="heptatorch.rankn-sgd.exact-source-content-recovery.v1",status="PASS_COMPLETE_SOURCE_BYTE_RECOVERY_ONLY",whole_original_index=pin(ib),whole_original_ZIP=pin(zb),original_members_whole_verified=32,transport_new_entities=transport,source_files=files,seven_call_relations=relations,new_helper=pin(helper),old_physical_identity_recovered=False,original_model_outputs_recovered=False,original_model_or_native_rerun=False,new_declaration_qualification=False,workspace_free_before=free,elapsed_seconds=time.monotonic()-start,controller=pin(Path(__file__).read_bytes()))
    rr=save(a.output/"REPORT.json",enc(d));signal.alarm(0);print(json.dumps(dict(status=d["status"],elapsed_seconds=d["elapsed_seconds"],report=rr),sort_keys=True),flush=True)
if __name__=="__main__":main()
