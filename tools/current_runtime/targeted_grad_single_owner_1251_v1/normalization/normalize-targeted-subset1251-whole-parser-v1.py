#!/usr/bin/env python3
"""Normalize only inter-function LF separators and use the unchanged parser."""
import hashlib,json,re,stat,sys,types,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=B/"targeted-grad-subset-leaves-draft-v1/source-v2/aggregate.hepta"
PS="591b17f5bc53b0ff3c0918f0265698c63ab5db7559261c8549f3a35defe3c200"
O=B/"targeted-grad-subset-leaves-draft-v1/source-v3-normalized"
BUILD=T/"build.py";BS="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PROVIDER=T/"integrated_activation1119_ssa/project.py";SP="94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53"
ALPHA=T/"integrated_activation1119_ssa/alpha.py";AS="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def read(p,pin=None):
 a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and sig(a)==sig(z) and len(raw)==a.st_size,"stable complete regular input "+str(p))
 need(pin is None or sha(raw)==pin,"whole input identity "+str(p))
 need(p not in WATCH or WATCH[p]==raw,"one input identity")
 WATCH[p]=raw;return raw
def module(p,pin,name):
 raw=read(p,pin);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(name,raw):
 with (O/name).open("xb")as f:f.write(raw)
 return dict(path=str(O/name),bytes=len(raw),sha256=sha(raw))
def save(name,obj):return write(name,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
 O.mkdir(parents=True,exist_ok=False)
 read(Path(__file__).resolve());raw=read(P,PS);build=module(BUILD,BS,"targeted_subset_original_parser");alpha=module(ALPHA,AS,"targeted_subset_original_alpha");provider=module(PROVIDER,SP,"targeted_subset_original_signature_provider")
 limits=dict(build.LIMITS)
 try:build.parse_source(raw)
 except ValueError as exc:
  baseline=dict(status="EXPECTED_ORIGINAL_PARSER_REJECTION_RETAINED",type=type(exc).__name__,message=str(exc),source_sha256=PS)
 else:raise AssertionError("source already accepted; normalization not justified")
 save("original-parser-rejection.json",baseline)
 rows=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S))
 need(len(rows)==1251 and len({m[1]for m in rows})==1251,"complete original1251 function census")
 header=raw[:rows[0].start()]
 need(re.fullmatch(rb"hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n",header) is not None,"exact original header without hidden top-level declarations")
 gaps=[];candidate_parts=[header];inverse_parts=[header];previous_end=len(header);offset=len(header);records=[]
 for m in rows:
  gap=raw[previous_end:m.start()]
  need(not gap or set(gap)=={10},"only LF separator bytes may change")
  if gap:gaps.append(dict(before_function=m[1].decode(),original_offset=previous_end,normalized_offset=offset,bytes=len(gap),hex=gap.hex()))
  candidate_parts.append(m[0]);inverse_parts.extend((gap,m[0]))
  records.append(dict(name=m[1].decode(),bytes=len(m[0]),sha256=sha(m[0])))
  previous_end=m.end();offset+=len(m[0])
 tail=raw[previous_end:];need(not tail,"no trailing bytes discarded")
 candidate=b"".join(candidate_parts);inverse=b"".join(inverse_parts)
 need(gaps and inverse==raw and sha(inverse)==PS and len(raw)-len(candidate)==sum(x["bytes"]for x in gaps),"whole original byte inverse")
 parsed=build.parse_source(candidate);need(parsed["functions"]==1251 and len(parsed["definitions"])==1251 and build.LIMITS==limits and limits["parameters"]==16,"unchanged complete original parser and limits")
 old={m[1].decode():m[0]for m in rows};need(parsed["definitions"]==old,"every complete body retained byte for byte")
 support={};sigs=provider.signatures(parsed["definitions"],support);need(len(sigs)==1273 and len(support)==2,"whole original support ABI")
 for p,b in support.items():need(read(p,sha(b))==b,"fixed support bytes")
 audits=[]
 for name,body in parsed["definitions"].items():
  alpha.audit(body,sigs,True);a=alpha.parse(body,sigs);maximum=max(len(b["parameters"])for b in a["blocks"]);need(maximum<=16,"original per-block parameter bound")
  audits.append(dict(name=name,sha256=sha(body),blocks=len(a["blocks"]),maximum_block_parameters=maximum))
 # Reconstruct independently using the normalized bytes and explicit offset records.
 restored=bytearray();cursor=0
 for gap in gaps:
  at=gap["normalized_offset"];need(cursor<=at<=len(candidate),"ordered complete inverse positions")
  restored.extend(candidate[cursor:at]);restored.extend(bytes.fromhex(gap["hex"]));cursor=at
 restored.extend(candidate[cursor:]);need(bytes(restored)==raw,"independent offset-based whole inverse")
 source=write("aggregate.hepta",candidate);write("complete-parent.hepta",raw)
 derivation=save("whole-source-derivation.json",dict(schema="heptatorch.targeted-subset.interfunction-normalization.v1",parent_path=str(P),parent_sha256=PS,source_sha256=sha(candidate),source_bytes=len(candidate),functions=1251,changed_function_bodies=[],unchanged_complete_functions=1251,changed_interfunction_gaps=gaps,removed_LF_bytes=len(raw)-len(candidate),exact_header_hex=header.hex(),whole_parent_byte_inverse=True,independent_offset_inverse=True,all_complete_bodies=records,original_parser_sha256=BS,original_parser_limits=limits))
 audit=save("all-function-ssa.json",dict(status="PASS_ORIGINAL_ALL1251_PARSER_GLOBAL_SSA_AND_CALL_ABI",source_sha256=sha(candidate),functions=1251,signature_count=len(sigs),audits=audits,original_signature_provider_sha256=SP,original_alpha_sha256=AS))
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all input bytes unchanged")
 inputs=save("input-inventory.json",[dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in sorted(WATCH.items(),key=lambda x:str(x[0]))])
 result=dict(status="PASS_NORMALIZED_ORIGINAL1251_PARSER_SSA_WHOLE_PARENT_INVERSE_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),parent_sha256=PS,functions=1251,blocks=parsed["blocks"],instructions=parsed["instructions"],removed_LF_bytes=len(raw)-len(candidate),normalized_gaps=len(gaps),unchanged_complete_functions=1251,changed_function_bodies=0,all_inputs_unchanged=True,whole_parent_byte_inverse=True,original_parser_sha256=BS,original_parser_limits_unchanged=True,maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),whole_derivation=derivation,all_function_ssa=audit,input_inventory=inputs,original_parser_rejection_retained=True,model_result_transferred=False,reference_changed=False,model_executed=False,compiler_executed=False,native_executed=False,cold_started=False,whole800_source_seal=False)
 save("report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as exc:
  if O.exists() and not (O/"failure.json").exists():save("failure.json",dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),source_sha256=PS,native_executed=False,compiler_executed=False))
  raise
