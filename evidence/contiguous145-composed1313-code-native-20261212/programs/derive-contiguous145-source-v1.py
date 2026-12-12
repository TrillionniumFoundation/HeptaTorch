#!/usr/bin/env python3
"""Independent complete Tensor.contiguous memory-format HIA source, original strict parser and partition."""
import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";Q=T/"tensor_memory_format_contiguous"
P=B/"integrated-retaintrue-math1300-draft-v1/source-v1";O=B/"tensor-contiguous-memory-format-draft-v1/source-v1"
BUNDLE=B/"continuation-inputs/contiguous145-hia-draft-v1.json";BUNDLE_SHA="670de99b8007ff4b58fb3e478792b2240b396a3a6601a509b9bb3be35ef91865"
PARENT="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a";WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();b=p.read_bytes();z=p.lstat();sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(b)==a.st_size,"stable complete source "+str(p))
 need(pin is None or sha(b)==pin,"fixed whole source "+str(p));need(str(p)not in WATCH or WATCH[str(p)]==b,"single source identity");WATCH[str(p)]=b;return b
def module(p,pin,name):
 b=read(p,pin);sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),bytes=len(b),sha256=sha(b))
def js(p,x):return write(p,(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def inverse(origin,derived,edits):
 f=origin
 for e in edits:
  a,z=e["before"].encode(),e["after"].encode();need(f.count(a)==e["count"],"whole forward occurrence");f=f.replace(a,z,e["count"])
 need(f==derived,"complete forward derivation");f=derived
 for e in reversed(edits):
  a,z=e["before"].encode(),e["after"].encode();need(f.count(z)==e["count"],"whole inverse occurrence");f=f.replace(z,a,e["count"])
 need(f==origin,"complete source byte inverse")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure source process")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve());bundle=json.loads(read(BUNDLE,BUNDLE_SHA))
 build=module(P/"build.py",BUILD,"contiguous_original_build");parent=read(P/"aggregate.hepta",PARENT);old=build.parse_source(parent)["definitions"];need(len(old)==1300,"entire actual frozen parent")
 read(P/"report.json","c372261308abd84fea4badd62761a45de4831ba2c2e9a5295475d5881aada0b5");read(P/"actual-authority-raw-v1.json","00c70f13ad55455963286022ffbcea604f50c1cb72a535c6dc18d26f8e6f9a46")
 reference=read(B/"tensor-contiguous-memory-format-draft-v1/reference-v1/observations.jsonl","b6d5175f55e7e4fe6defa08e468d41a062a811aec647900e0b578526a39e2604")
 need(len(reference.splitlines())==1428,"complete independent fixed observations")
 read(Q/"reference-contract.json","7ad608e2d872a676f8410eb51ab142dabe0fcf472aa996817c509a8d8baf0aa1")
 clone=read(T/"tensor_memory_format_clone_v2/kernels.hepta","2fec45528af60608a3edd8a760b8011f14682e2ad65989ff4d71694ab45ea923")
 clone_defs=build.parse_source(b"hia-asm.v1 hepta.hia.program.v8 clone_origin\n"+clone)["definitions"]
 query_path=B/"is-contiguous-native-draft-v1/source-v1/added/native_is_contiguous_channels_last.hepta"
 query=read(query_path,"aebf3475a59f173270ceda5a436cbb647fc2a61acf60100b2fe9d7573f1e707a")
 wrapper_origin=read(T/"tensor_memory_format_clone/command.hepta","38fd14e33f7f2fe0245c49e44072f13bf6711a54978d1d6c6a493aa8e3f25096")
 derivations=[]
 for key,origin,edits in [
 ("copy",clone_defs["native_memory_format_clone_copy"],[dict(before="native_memory_format_clone_copy",after="native_tensor_contiguous_copy",count=1)]),
 ("layout",clone_defs["native_memory_format_clone_channels_last"],[dict(before="native_memory_format_clone_channels_last",after="native_tensor_contiguous_channels_last_layout",count=1)]),
 ("predicate",query,[dict(before="native_is_contiguous_channels_last",after="native_tensor_contiguous_is_channels_last",count=1)]),
 ("command",clone_defs["native_memory_format_clone_command"],[dict(before="native_memory_format_clone_command",after="native_tensor_contiguous_command",count=1),dict(before='"native_memory_format_clone"',after='"native_tensor_contiguous"',count=1)]),
 ("wrapper",wrapper_origin,[dict(before='{"value":143}',after='{"value":145}',count=1),dict(before="native_memory_format_clone_command",after="native_tensor_contiguous_command",count=1),dict(before="memory_format_previous_command",after="contiguous_memory_format_previous_command",count=1)])]:
  derived=bundle[key].encode();inverse(origin,derived,edits)
  derivations.append(dict(key=key,original=write(O/"helper-origins"/(key+".hepta"),origin),derived=write(O/"helper-derived"/(key+".hepta"),derived),edits=edits,whole_byte_inverse=True))
 alias=old["command"].replace(b"fn command(",b"fn contiguous_memory_format_previous_command(",1)
 inverse(old["command"],alias,[dict(before="fn command(",after="fn contiguous_memory_format_previous_command(",count=1)])
 added=[alias]+[bundle[k].encode()for k in ("copy","layout","predicate","method","command")]
 suffix=b"".join(added);candidate=parent.replace(old["command"],bundle["wrapper"].encode(),1)+suffix
 new=build.parse_source(candidate)["definitions"];added_names=set(new)-set(old)
 need(len(new)==1306 and len(added_names)==6 and {n for n in old if new[n]!=old[n]}=={"command"},"complete six additions and one wrapper change")
 restored=candidate[:-len(suffix)].replace(bundle["wrapper"].encode(),old["command"],1);need(restored==parent,"entire parent recovered including separators")
 for n in old:need(new[n]==old[n]or n=="command","all other original function bytes unchanged")
 callsite='{"function":"native_tensor_contiguous"}';need(new["native_tensor_contiguous_command"].count(callsite.encode())==1,"one public call route")
 method=bundle["method"].encode();identity=method[method.index(b"block identity("):method.index(b"block identity_done(")]
 need(b'"function":"native_softmin_protocol_public_acquire"'in identity and b"to_view_refresh"not in identity,"identity owns one public reference and does not refresh")
 owners=read(P/"owners.hepta",build.SUPPORT["owners"]);rng=read(T/"source/units/rng03.hepta",build.SUPPORT["rng03"])
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","contiguous_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","contiguous_original_signatures")
 support={};sigs=provider.signatures(new,support)
 for p,b in support.items():need(read(p,sha(b))==b,"whole ABI source")
 for supp in (owners,rng):
  for n,(params,results,effects)in build.parse_source(supp,unit=True)["signatures"].items():
   sig=(tuple(x.decode()for x in params),tuple(x.decode()for x in results));need(n not in sigs or sigs[n]==sig,"actual support ABI");sigs[n]=sig
 audits=[]
 for n,body in new.items():
  alpha.audit(body,sigs,True);parsed=alpha.parse(body,sigs);maximum=max(len(x["parameters"])for x in parsed["blocks"]);need(maximum<=16,"original16 block parameter maximum")
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(parsed["blocks"]),maximum_block_parameters=maximum))
 part=module(T/"partition.py","72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4","contiguous_original_partition");need(part.build.LIMITS==build.LIMITS,"original complete partition limits");part.build=build
 units=part.partition(candidate,rng,owners,"tensor_contiguous1306");parsed=build.parse_source(candidate);source=sha(candidate)
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="tensor-contiguous1306-v1",runtime=dict(path="runtime.hepta",sha256=source,**{k:parsed[k]for k in ("functions","blocks","instructions")}),units=[])
 write(O/"partition/runtime.hepta",candidate)
 for n,u in units:
  path="units/"+n+".hepta";write(O/"partition"/path,u);manifest["units"].append(dict(name=n,path=path,sha256=sha(u)))
 js(O/"partition/manifest.json",manifest);_,_,summary=build.check_sources(manifest,O/"partition",read)
 before=write(O/"before/command.hepta",old["command"]);after=write(O/"after/command.hepta",new["command"])
 added_files=[dict(name=n,**write(O/"added"/(n+".hepta"),new[n]))for n in sorted(added_names)]
 write(O/"aggregate.hepta",candidate);write(O/"complete-parent.hepta",parent);write(O/"build.py",read(P/"build.py",BUILD));write(O/"owners.hepta",owners)
 write(O/"step_impl.hepta",read(P/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"))
 js(O/"whole-source-derivation.json",dict(parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=source,functions=1306,changed_functions=[dict(name="command",before=before,after=after)],added_functions=added_files,appended_functions_in_order=[b.split(b"(",1)[0][3:].decode()for b in added],whole_parent_byte_inverse=True,unchanged_complete_functions=1299,unchanged=[dict(name=n,bytes=len(old[n]),sha256=sha(old[n]))for n in old if n!="command"],helper_whole_inverses=derivations,original_support_unchanged=True))
 js(O/"all-function-ssa.json",dict(source_sha256=source,functions=1306,audits=audits))
 contract=dict(schema="heptatorch.tensor-contiguous.memory-format.source.v1",parent_source_sha256=PARENT,source_sha256=source,functions=1306,wire_opcode=145,command_words=["opcode","public_tensor_handle","memory_format","reserved0","reserved0","reserved0","reserved0","reserved0"],formats={"omitted_or_contiguous":0,"preserve":1,"channels_last":2,"channels_last_3d":3,"explicit_None_invalid":4},ranks=[0,1,2,3,4],dtypes=[0,1,2,4,5,6],F32_autograd=True,identity_has_same_Tensor_Storage_Version_offset_and_strides=True,identity_adds_one_public_reference_not_Storage_owner=True,identity_does_not_refresh_or_record=True,copy_has_new_Storage_Version_and_CloneBackward17=True,preserve_only_succeeds_when_already_C_contiguous=True,channels_last_3d_rejected_in_rank0to4_domain=True,invalid_formats_status=7,unsupported_rank_or_preserve_copy_status=1,full_reference_cases=1428,reference_sha256=sha(reference),native_qualification_transferred=False,compiler_or_native_executed=False)
 js(O/"source-contract.json",contract)
 controls=[]
 for n in sorted(added_names|{"command"}):
  b=new[n];variant=candidate.replace(b,b.replace(b"effects(read,write,trap)",b"effects(read,trap)",1),1)
  need(variant!=candidate and sha(variant)!=source,"whole identity refuses changed effects")
  controls.append(dict(name=n,variant_sha256=sha(variant),whole_source_identity_rejected=True))
 js(O/"integrity-controls.json",dict(negative_controls=controls,scope="whole-byte source integrity, not semantic native tests"))
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all whole inputs unchanged")
 js(O/"input-inventory.json",{p:dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))for p,b in WATCH.items()})
 report=dict(status="PASS_CONTIGUOUS145_SOURCE_INVERSE_PARSER_ALL_SSA_PARTITION_ONLY",source_sha256=source,parent_sha256=PARENT,functions=1306,blocks=parsed["blocks"],instructions=parsed["instructions"],units=len(units),changed_functions=["command"],added_functions=sorted(added_names),maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),whole_parent_byte_inverse=True,unchanged_complete_functions=1299,helper_complete_inverses=5,reference_cases=1428,source_integrity_controls=len(controls),all_inputs_unchanged=True,partition_summary=summary,native_executed=False,compiler_executed=False,old_qualification_transferred=False)
 js(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","source_sha256","functions","blocks","units","whole_parent_byte_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():js(O/"failure.json",dict(status="FAIL_SOURCE",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False))
  raise
