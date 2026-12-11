#!/usr/bin/env python3
"""Exact forward/backward union with complete ancestry through frozen ca97."""
import argparse, hashlib, importlib.util, json, re, stat, sys
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
SOURCE="5da39b4feafee4079211e7ee72caae8dd67e8c28607ebe247da06a022852ea3d"
PARENT="ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea"
NORMALIZED="da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9"
PRIMARY="d2ec127b50b937c41c3f42617d68d1964d0dc80c18ba69ec0cdc936da72c2c85"
SECONDARY="cb8d2a9d786ef6bd3a248565c58f79da144d6b90ddabc426ce86a1648970ba8e"
NORM_DERIVATION="3dc348e06f5274cbed1de9acb302ec9ef53df7832fc3087fb7d1dac538169e3a"
FUNCTIONS=1248
PARENT_FUNCTIONS=1233
CHANGED=("back_softmax_group","softmax_forward_group","softmax_group")
HELPERS=("native_softmax_backward_eligible_f32","native_softmax_backward_map_f32","native_softmax_backward_lane_f32","native_softmax_backward_sum_f32","native_softmax_backward_log_value_f32")
ADDED=tuple(['native_softmax_sum_lane', 'native_softmax_sum_avx2', 'native_softmax_binary_f32', 'native_softmax_last_profile', 'native_softmax_max_nan', 'native_softmax_exp_nan', 'native_softmax_exp_input', 'native_softmax_normalize_nan', 'native_logsoftmax_log_positive', 'native_logsoftmax_output_nan', 'native_softmax_backward_eligible_f32', 'native_softmax_backward_map_f32', 'native_softmax_backward_lane_f32', 'native_softmax_backward_sum_f32', 'native_softmax_backward_log_value_f32'])
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
MODULES={
 "formal":{"directory":"softmin_autograd_protocol_v2_formal","project_sha256":"42d1f7cce4a5304359db39177fdb634a21d135d3ca3ceb047afc2ed45bcedc9f","contract_sha256":"b53b7a84a1896e1930f5ada13d8dcd4a324e85dd035e54382eb979d72fa2e3c6"},
 "reduction":{"directory":"softmax_lastdim_reduction_f32","project_sha256":"cfc8d3a3bc5a22346c72668f385f7befd46f9b422370fcaae72e9cd23cb664b7","contract_sha256":"bf00919f18e5d4dcc46075c1e944f4bc4e7d55e82c58e48c051af0d80eb14118"},
 "softmax_nan":{"directory":"softmax_lastdim_nan_f32","project_sha256":"a2ccd8bd7e644ec3d4019bfcf4a4f2387bec0d6ff8b6f60189e7c990cf1256e5","contract_sha256":"bb7ec73d208dcbeefbd56640f53e3d438fc9f1e157f79905d74b000dadad228d"},
 "logsum":{"directory":"logsoftmax_lastdim_reduction_f32","project_sha256":"f2ca448440be74b3f29437c28d2120cc396c02037b5a1e34012fe46ed29e7009","contract_sha256":"586c28b12f1f2fb16fa69a700e7d295c87a87b7c4b6a398005bac19cd98e841a"},
 "sleef":{"directory":"logsoftmax_lastdim_sleef_log_f32","project_sha256":"14cfd0cd7357288ce70b5de2b58dead0fce82e8e4b543212047360fb68917b4e","contract_sha256":"224ae4bd5f923ee1fed0353f6ecc6ac3a3c87a360bed44251828024b1f5ef69b"},
 "forward_union":{"directory":"softmax_logsoftmax_forward_union_f32","project_sha256":"7727d45b124d2b3ab0de9e1aa0f6bcbc17a5fee3ee828bdcbf8bfe0576bab266","contract_sha256":"57b9cc3310b9e69e7ee5a9dcebc5a15e886ee33b09b503c42ccb4ad68cf9836c"},
 "log_nan":{"directory":"logsoftmax_lastdim_nan_f32","project_sha256":"9d4f57fca08929f14b3851d8d568ec536278cd3b25e00edb1695657b218d54bc","contract_sha256":"bd50c0d9a30280826ad1f9d85523ab88cf0ed94e80555630daca2b02b70c184c"},
 "backward":{"directory":"softmax_lastdim_backward_f32","project_sha256":"19f7f83b7f4b0ca70e5d92ac6212120374826fed67426976842de01e68a9bb6e","contract_sha256":"d8bcff8add3a19cfbd2aa29a38a286122cfa600da9c02cc345a80c4606e21450"}
}
_CACHE={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 p=Path(path);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete regular source input")
 raw=p.read_bytes();z=p.lstat()
 key=lambda v:(v.st_dev,v.st_ino,v.st_mode,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
 need(key(a)==key(z) and (pin is None or sha(raw)==pin),"stable entire input identity: "+str(p))
 return raw
def once(raw,before,after):
 need(raw.count(before)==1,"one exact complete replacement")
 return raw.replace(before,after,1)
def bodies(raw,aggregate=True):
 matches=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]",raw))
 need(matches and raw[:matches[0].start()]==(ENVELOPE if aggregate else b""),"entire original source envelope")
 need(len(matches)==len(re.findall(rb"(?m)^fn ",raw)),"every actual function start")
 result={};pieces=[raw[:matches[0].start()]]
 for i,m in enumerate(matches):
  segment=raw[m.start():matches[i+1].start() if i+1<len(matches) else len(raw)]
  ends=list(re.finditer(rb"(?m)^end\n",segment))
  need(len(ends)==1,"exactly one terminal end LF in each complete function")
  body=segment[:ends[0].end()];gap=segment[ends[0].end():];name=m[1].decode()
  need(name not in result and body.endswith(b"end\n"),"one complete native body")
  need(gap==b"\n"*len(gap),"only LF function separator bytes")
  result[name]=body;pieces.extend((body,gap))
 need(b"".join(pieces)==raw,"all original bodies, ends, separators and envelope recovered")
 return result
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def load(name):
 row=MODULES[name];directory=RUNTIME/row["directory"]
 read(directory/"source-contract.json",row["contract_sha256"])
 path=directory/"project.py";raw=read(path,row["project_sha256"])
 if name not in _CACHE:
  spec=importlib.util.spec_from_file_location("softmax1248_"+name,path)
  m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_CACHE[name]=m
 return _CACHE[name]
def base():return load("formal")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def contract():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and __debug__ and not sys.flags.optimize,"isolated unoptimized CPython3.12")
 c=json.loads(read(HERE/"source-contract.json"))
 need(c["schema"]=="heptatorch.integrated-softmax-logsoftmax1248.source.v1" and c["source_sha256"]==SOURCE and c["parent_source_sha256"]==PARENT,"entire selected source identities")
 need(c["functions"]==FUNCTIONS and c["parent_functions"]==PARENT_FUNCTIONS and c["primary_source_sha256"]==PRIMARY and c["secondary_source_sha256"]==SECONDARY,"whole branch identities")
 need(c["modules"]==MODULES and c["normalization_derivation_sha256"]==NORM_DERIVATION,"all exact production module identities")
 need(c["changed_parent_functions"]==list(CHANGED) and c["added_functions"]==list(ADDED),"complete source change domain")
 need(set(c["source_files"])=={"project.py","prepare.py","derivation.json"},"exact local production input roles")
 for name,pin in c["source_files"].items():read(HERE/name,pin)
 return c
def source_sha256():return contract()["source_sha256"]
def normalization():
 directory=RUNTIME/"softmax_normalization_f32"
 d=json.loads(read(directory/"derivation.json",NORM_DERIVATION))
 need(d["source_sha256"]==NORMALIZED and d["parent_source_sha256"]==PARENT and d["functions"]==PARENT_FUNCTIONS,"complete normalization identities")
 need(set(d["changed"])=={"softmax_group","softmax_forward_group"} and d["added"]==[],"two whole normalization bodies only")
 files={}
 for name,row in d["files"].items():
  path=PurePosixPath(name);need(str(path)==name and not path.is_absolute() and not {"",".",".."}&set(path.parts),"canonical normalization role")
  raw=read(directory/name,row["sha256"]);need(len(raw)==row["bytes"],"complete normalization input length");files[name]=raw
 return d,files
def normalize(parent):
 need(sha(parent)==PARENT,"whole ca97 source")
 d,files=normalization();old=bodies(parent);result=parent
 for name,row in d["changed"].items():
  before=files["origin/"+name+".hepta"];after=files[name+".hepta"]
  need(old[name]==before and sha(before)==row["original_sha256"] and sha(after)==row["derived_sha256"],"complete normalization origins")
  result=once(result,before,after)
 need(sha(result)==NORMALIZED,"entire normalized source");return result
def denormalize(candidate):
 need(sha(candidate)==NORMALIZED,"whole normalized source")
 d,files=normalization();parent=candidate
 for name in reversed(list(d["changed"])):parent=once(parent,files[name+".hepta"],files["origin/"+name+".hepta"])
 need(sha(parent)==PARENT and normalize(parent)==candidate,"whole ca97 inverse with all LF bytes retained");return parent
def forward_branches(primary):
 need(sha(primary)==PRIMARY,"whole frozen final forward source")
 union=load("log_nan").recover_parent(primary)
 branches=load("forward_union").recover_branches(union)
 normalized=load("reduction").recover_parent(branches["common"])
 need(sha(normalized)==NORMALIZED,"entire common normalized ancestor")
 return dict(primary=primary,union=union,softmax_nan=branches["primary"],sleef=branches["secondary"],logsum=branches["logsum"],finite_sum=branches["common"],normalized=normalized)
def merge(primary,secondary):
 contract();need(sha(primary)==PRIMARY and sha(secondary)==SECONDARY,"exact full donor source identities")
 sources=forward_branches(primary);back=load("backward")
 need(tuple(back.HELPERS)==HELPERS and back.recover_parent(secondary)==sources["normalized"],"both whole branch parents have the same ancestor")
 p=bodies(primary);s=bodies(secondary);o=bodies(sources["normalized"])
 need(len(p)==1243 and len(s)==1238 and len(o)==PARENT_FUNCTIONS,"complete branch function domains")
 need(p["back_softmax_group"]==o["back_softmax_group"] and set(s)-set(o)==set(HELPERS),"unchanged primary backward origin and only five donor helpers")
 need({n for n in o if s[n]!=o[n]}=={"back_softmax_group"},"secondary changes exactly the inherited backward body")
 files=back.inputs();suffix=b"".join(files[name+".hepta"] for name in HELPERS)
 need(all(s[name]==files[name+".hepta"] for name in HELPERS),"all helper bodies match full secondary")
 result=once(primary,p["back_softmax_group"],s["back_softmax_group"])+suffix
 actual=bodies(result)
 need(len(actual)==FUNCTIONS and list(actual)==list(p)+list(HELPERS),"entire final ordered function domain")
 need({n for n in p if p[n]!=actual[n]}=={"back_softmax_group"},"only one whole primary body changed")
 calls=lambda raw:set(re.findall(rb'"function":"([^"]+)"',raw))
 need(calls(result)-{n.encode() for n in actual}==calls(primary)-{n.encode() for n in p},"unchanged external support-call domain")
 need(sha(result)==SOURCE,"entire final selected source");return result
def construct(parent):
 contract();normalized=normalize(parent)
 finite=load("reduction").construct(normalized)
 softmax=load("softmax_nan").construct(finite)
 logsum=load("logsum").construct(finite)
 sleef=load("sleef").construct(logsum)
 union=load("forward_union").construct(softmax,sleef)
 primary=load("log_nan").construct(union)
 secondary=load("backward").construct(normalized)
 return merge(primary,secondary)
def recover_branches(candidate):
 contract();need(sha(candidate)==SOURCE,"whole final source identity")
 back=load("backward");files=back.inputs()
 suffix=b"".join(files[n+".hepta"] for n in HELPERS)
 need(candidate.endswith(suffix),"entire frozen backward suffix")
 result=candidate[:-len(suffix)];current=bodies(candidate)["back_softmax_group"]
 origin=files["origin/back_softmax_group.hepta"]
 result=once(result,current,origin);need(sha(result)==PRIMARY,"every original final-forward source byte recovered")
 sources=forward_branches(result);secondary=back.construct(sources["normalized"])
 need(sha(secondary)==SECONDARY and merge(result,secondary)==candidate,"entire dual-parent inverse and exact reconstruction")
 sources["secondary"]=secondary;return sources
def recover_parent(candidate):
 sources=recover_branches(candidate);parent=denormalize(sources["normalized"])
 need(sha(parent)==PARENT and construct(parent)==candidate,"entire ca97 source inverse and reconstruction")
 return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all selected functions under original generic parser restrictions")
 sigs=signatures(parsed["definitions"])
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual repository")
 watched=dict(base().verify_inputs(repository))
 def add(path,pin=None):
  path=Path(path);raw=read(path,pin)
  need(path not in watched or watched[path]==raw,"one whole physical input identity");watched[path]=raw
 for row in MODULES.values():
  directory=RUNTIME/row["directory"];add(directory/"project.py",row["project_sha256"]);add(directory/"source-contract.json",row["contract_sha256"])
  c=json.loads(watched[directory/"source-contract.json"])
  for field in ("source_files","component_files","local_inputs"):
   for name,pin in c.get(field,{}).items():
    path=PurePosixPath(name);need(str(path)==name and not path.is_absolute() and not {"",".",".."}&set(path.parts),"canonical complete component role")
    add(directory/name,pin)
 d,_=normalization();directory=RUNTIME/"softmax_normalization_f32";add(directory/"derivation.json",NORM_DERIVATION)
 for name,row in d["files"].items():add(directory/name,row["sha256"])
 for name,pin in contract()["source_files"].items():add(HERE/name,pin)
 add(HERE/"source-contract.json")
 return watched
def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"entire parent and candidate identities")
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"complete bidirectional source inverse")
 old=bodies(parent);new=bodies(candidate)
 need(list(new)==list(old)+list(ADDED) and {n for n in old if old[n]!=new[n]}==set(CHANGED),"all and only declared whole source changes")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=list(CHANGED),added_functions=list(ADDED),complete_parent_byte_inverse=True,complete_forward_backward_dual_parent_inverse=True,all_original_generic_and_alpha_gates_retained=True,native_execution_performed=False,native_qualification_transferred=False)
def apply_extension(parent):return construct(parent)
def project(fixed858):return construct(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"whole inherited fixed858 ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all actual complete source inputs bound")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"whole actual parent to canonical800")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete inputs unchanged")
 proof=verify_parent(parent,candidate)
 proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 parent=read(a.parent_source.resolve(strict=True),PARENT);candidate=construct(parent);proof=verify_parent(parent,candidate)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
 (a.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=="__main__":main()
