#!/usr/bin/env python3
"""Independent read-only d964 link-capacity review. Never starts native tools or a VM."""
import base64,gc,gzip,hashlib,json,os,re,resource,signal,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
ART=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829")
ROOT=BASE/"owner/d964-link-capacity-independent-v1"
OUT=ROOT/"actual-v1"
LINK_SOURCE=ART/"toolchain/build/sources/candidate-linker.hepta"
CAP=16777216
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":CAP,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
TOOLS={"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"linker":{"bytes":450560,"sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"}}
CONFIG={
 "d964":{"native":BASE/"native-lowprecision015-v1/natived9640966-lowprecision-reachable-local-v1","package":BASE/"native-lowprecision015-v1/source-repair-v3/package","profile":{"bytes":58666,"sha256":"9603706bdc390c65eedd86234824a8e3c5d4784a23ec6c0f3e81d78336336ba5"},"runtime":{"bytes":15789081,"sha256":"d96409664eb10aab8fdc47b71dbd7b46865b8cebd7594d4fdfe8943af280ade4"},"build":{"bytes":87263,"sha256":"5533e9b288aa51b91988169a2d76288baa90101192cf8420b82baa10e59f4c5e"},"report":{"bytes":89547,"sha256":"c063ffbd4e6740d5ea2109f50818c3362a82ff47da3ccbfa563857f1a9978dda"},"terminal":BASE/"native-lowprecision015-v1/REPAIRED_NATIVE65_EXEC_FINAL.json","counts":{"functions":4539,"blocks":44722,"instructions":210815,"units_planned":64},"exit":1},
 "3d":{"native":BASE/"source/native3d4d6ce9-parameters-sgd-local-v1","package":BASE/"source/fixed-parameters-on9177-v1/actual-v1/package","profile":{"bytes":80528,"sha256":"c2606c4f67759ec04170cb6372c5d909596faafa85475d022ad310a5423eead8"},"runtime":{"bytes":15855961,"sha256":"3d4d6ce9d366198fa26066754047cccfc58b7a9a6c96da02a69b20beef4eeadc"},"build":{"bytes":108171,"sha256":"a2f7ca3cd2a0b7034f8509c5ba4beb184abd0bcddfb6cccd14c1e517fecf504e"},"report":{"bytes":217737,"sha256":"31f9ca88b8b040a9aceb65da5dbd64d0030ee2ae7c22ecabf84a727edd266c32"},"terminal":BASE/"source/fixed-parameters-on9177-v1/ACTUAL_NATIVE_COMMAND_TERMINAL.json","counts":{"functions":4526,"blocks":44616,"instructions":209865,"units_planned":64},"exit":0}
}
CENSUS={};ASSERTIONS=0;GATES=[];CRITICAL=set();SOURCE_PROOF={}
class Refusal(ValueError):pass
def need(ok,msg):
 global ASSERTIONS
 ASSERTIONS+=1
 if not ok:raise Refusal(msg)
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def brief(p):return {k:p[k]for k in("bytes","sha256")}
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pairs(ps):
 d={}
 for k,v in ps:
  need(k not in d,"duplicate JSON key");d[k]=v
 return d
def js(b):return json.loads(b,object_pairs_hook=pairs)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(p,expected=None,critical=False):
 p=Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input path "+str(p))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"unique regular input")
  raw=f.read();need(f.read(1)==b"","actual file EOF");b=os.fstat(f.fileno())
 need(fields(a)==fields(b)==fields(p.lstat())and len(raw)==a.st_size,"stable whole file")
 row={"path":str(p),**pin(raw),"physical_fields":fields(a)}
 if expected is not None:
  need(brief(row)==brief(expected),"input body pin "+str(p))
  if "git_blob_sha"in expected:need(row["git_blob_sha"]==expected["git_blob_sha"],"input Git body "+str(p))
 if str(p)in CENSUS:need(CENSUS[str(p)]==row,"entire readback and physical identity unchanged")
 CENSUS[str(p)]=row
 if critical:CRITICAL.add(str(p))
 return raw
def put(name,x):
 b=x if isinstance(x,bytes)else enc(x);p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"create-only output complete");f.flush()
 with p.open("rb")as f:need(f.read()==b and f.read(1)==b"","complete output EOF")
 return {"path":name,**pin(b)}
def gate(ok,block,kind,operands,label,unit=None,section=None,active=True):
 GATES.append({"profile":label,"unit":unit,"section":section,"HIA_block":block,"predicate":kind,"operands":operands,"result":bool(ok),"in_inferred_pre_refusal_prefix":active})
 need(ok,"guard "+block+" "+kind)
def word(b,o,n):need(0<=o<=len(b)-n,"bounded little-endian read");return int.from_bytes(b[o:o+n],"little")
def bound(n,o,z):return z<=n and o<=n-z
def align(n,a):return ((n+a-1)&((1<<64)-1))&((-a)&((1<<64)-1))
def hia_functions(raw):
 starts=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw));need(len(starts)==44,"complete fixed linker44 functions")
 return {m[1].decode():raw[m.start():starts[i+1].start()if i+1<len(starts)else len(raw)]for i,m in enumerate(starts)}
def hia_block(fn,name):
 m=re.search(rb"(?m)^block "+name.encode()+rb"\(",fn);need(m is not None,"HIA block exists")
 end=fn.find(b"\nblock ",m.end());end=fn.find(b"\nend\n",m.end())if end<0 else end
 need(end>=m.end(),"complete HIA block terminator")
 return fn[m.start():end+1]
def bind_linker_source():
 raw=read(LINK_SOURCE,{"bytes":309879,"sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},True);fns=hia_functions(raw)
 exact={
 ("f11","b0"):'block b0(v0:u64,v1:u64)\n  v2:u64 = int.add.wrap(v0,v1)\n  v3:u64 = const() {"value":1}\n  v4:u64 = int.sub.wrap(v2,v3)\n  v5:u64 = const() {"value":0}\n  v6:u64 = int.sub.wrap(v5,v1)\n  v7:u64 = bit.and(v4,v6)\n  ret(v7)\n',
 ("f1","b68"):'block b68(v943:readbuf,v944:mutbuf)\n  v981:u64 = const() {"value":0}\n  ret(v981)\n',
 ("f0","b25"):'block b25(v189:readbuf,v190:mutbuf,v191:mutbuf)\n  v199:u64 = const() {"value":4294967295}\n  v200:u32 = int.cast(v199) {"mode":"wrap"}\n  ret(v200)\n'}
 for (fn,b),body in exact.items():need(hia_block(fns[fn],b)==body.encode(),"whole HIA formula body "+fn+"/"+b)
 for fn,block,fragments in [
  ("f0","b24",['v180:u64 = const() {"value":4096}','v181:u64 = call(v168,v179,v180) {"function":"f15"}','v187:u64 = call(v166,v168) {"function":"f1"}','branch v188 b25(v166,v167,v168) b26(v166,v167,v168,v170)']),
  ("f1","b67",['v935:u64 = select(v933,v934,v929)','v937:u64 = call(v936,v926) {"function":"f11"}','v938:u64 = const() {"value":16777216}','v939:bool = compare.gt(v937,v938)','v940:u64 = int.sub.wrap(v938,v937)','v941:bool = compare.gt(v925,v940)','v942:bool = bool.or(v939,v941)','branch v942 b68(v911,v912)']),
  ("f0","b26",['v204:u64 = call(v202,v203) {"function":"f11"}','v205:u64 = const() {"value":16777216}','v206:bool = compare.gt(v204,v205)']),
  ("f0","b27",['v224:u64 = int.sub.wrap(v223,v212)','v225:bool = compare.gt(v222,v224)']),
  ("f0","b30",['v242:u64 = int.add.wrap(v237,v241)']),
  ("f0","b56",['buffer.fill_range(v573,v586,v587,v588)','v589:u64 = call(v573,v574) {"function":"f6"}']),
  ("f5","b24",['v387:u64 = int.sub.wrap(v379,v386)','v388:u64 = select(v384,v387,v379)']),
  ("f5","b26",['v433:u64 = const() {"value":2147483647}','v436:u64 = const() {"value":18446744071562067968}'])]:
  b=hia_block(fns[fn],block)
  for frag in fragments:need(frag.encode()in b,"fixed source operation "+fn+"/"+block)
 selected={n:{"source":fns[n].decode(),"pin":pin(fns[n])}for n in("f0","f1","f4","f5","f6","f7","f10","f11","f12","f13","f14","f15","f16")}
 SOURCE_PROOF.update({"whole_linker":pin(raw),"functions":selected,"method":"Direct ELF/header/section arithmetic predicates derived from complete fixed source. No HIA interpreter, compiler, linker, subprocess or VM is invoked.","layout_initial_state":{"word0_object_count":64,"word8_sections":0,"word16_symbols":0,"word40_nonwrite_cursor":4096,"word48_write_cursor":0},"allocation_rule":"effective flags & 2; choose word48 iff flags & 1, otherwise word40; align f11; reject aligned > 16777216 OR size > (16777216-aligned) modulo u64. Note: comparison is strict >, not >=.","post_f1_rule":"page-align word40 to4096; reject rounded>cap or word48>cap-rounded; projected image bytes=rounded+word48.","earliest_refusal_scope":"first static source-derived guard on exact readback bytes; native process emitted no instruction trace; never label this an observed native PC."})
 return fns

def note_valid(body):
 if len(body)<16:return False
 if word(body,0,4)!=4 or word(body,8,4)!=5 or word(body,12,4)!=5590599:return False
 desc=word(body,4,4)
 if desc!=len(body)-16 or desc&7:return False
 for p in range(16,len(body),16):
  if len(body)-p<16 or word(body,p,4)!=3221225474 or word(body,p+4,4)!=4 or word(body,p+8,4)>3:return False
 return True
def sections_and_layout(raw,name,label,index,state,object_offset=0):
 def g(ok,b,k,vals,sec=None):
  gate(ok,"f1/"+b,k,vals,label,name,sec,state["first_refusal"]is None)
 n=len(raw);g(n>=64,"b5","object_size>=64",{"bytes":n})
 g(word(raw,0,7)==282584257676671,"b9","ELF64_little_endian_version1",{"first7_hex":raw[:7].hex()})
 g(raw[7]in(0,3),"b10/b12","OSABI_0_or3",{"OSABI":raw[7]})
 g(raw[8]==0,"b14","ABI_version0",{"ABI_version":raw[8]})
 g(word(raw,16,8)==4299030529,"b17","ET_REL_EM_X86_64_version1",{"word16":word(raw,16,8)})
 g(word(raw,24,8)==0,"b18","entry0",{"entry":word(raw,24,8)})
 g(word(raw,32,8)==0,"b20","program_header_offset0",{"phoff":word(raw,32,8)})
 g(word(raw,48,4)==0,"b23","ELF_flags0",{"flags":word(raw,48,4)})
 g(word(raw,52,2)==64,"b24","ELF_header_size64",{"ehsize":word(raw,52,2)})
 g(word(raw,56,2)==0,"b26","program_header_count0",{"phnum":word(raw,56,2)})
 g(word(raw,58,2)==64,"b28","section_entry_size64",{"shentsize":word(raw,58,2)})
 off=word(raw,40,8);cnt=word(raw,60,2);strings=word(raw,62,2)
 g(cnt>0,"b31","section_count_nonzero",{"count":cnt})
 g(cnt<=4096-state["sections"],"b32","aggregate_section_count<=4096",{"prior":state["sections"],"count":cnt,"remaining":4096-state["sections"]})
 g(strings<cnt,"b34","section_name_table_index<count",{"index":strings,"count":cnt})
 g(off>=64,"b36","section_table_offset>=64",{"offset":off})
 g(bound(n,off,cnt*64),"b38","complete_section_table_in_object",{"object_bytes":n,"offset":off,"table_bytes":cnt*64})
 hs=[struct.unpack_from("<IIQQQQIIQQ",raw,off+j*64)for j in range(cnt)]
 st=hs[strings];need(bound(n,st[4],st[5]),"section-name table entire body bounded")
 names=raw[st[4]:st[4]+st[5]];rows=[];symtab=None;allocs=[]
 for j,s in enumerate(hs):
  sn,typ,flags,addr,at,size,link,info,alignment,entsize=s
  need(sn<len(names),"section name offset in table");end=names.find(b"\0",sn);need(end>=sn,"complete section-name NUL")
  nm=names[sn:end].decode("ascii")
  row={"index":j,"name":nm,"header_offset":off+j*64,"request_header_offset":object_offset+off+j*64,"header_hex":raw[off+j*64:off+(j+1)*64].hex(),"sh_name":sn,"type":typ,"flags":flags,"address":addr,"offset":at,"size":size,"link":link,"info":info,"alignment_raw":alignment,"alignment_effective":alignment or 1,"entry_size":entsize,"in_inferred_pre_refusal_prefix":state["first_refusal"]is None}
  if j==0:g(raw[off:off+64]==bytes(64),"b45/b47/b48","NULL_section_all64_zero",{"header_hex":row["header_hex"]},j)
  g(typ==8 or bound(n,at,size),"b52","non_NOBITS_body_in_object",{"type":typ,"object_bytes":n,"offset":at,"size":size},j)
  a=alignment or 1
  g(a<=4096 and a&(a-1)==0,"b54","alignment_power2_at_most4096",{"raw":alignment,"effective":a},j)
  effective=flags
  if typ==7 and flags&2:
   g(flags==2,"b57","allocated_NOTE_flags_exact2",{"flags":flags},j)
   g(note_valid(raw[at:at+size]),"b59/f7","complete_fixed_GNU_property_note",{"body":pin(raw[at:at+size])},j)
   effective=0
  row["effective_flags"]=effective
  if typ!=8:row["body_pin"]=pin(raw[at:at+size])
  else:row["body_pin"]=None
  if effective&2:
   g(typ in(1,8)and effective&~7==0 and effective&5!=5 and not(typ==8 and effective&4),"b64","allowed_alloc_section_type_flags",{"type":typ,"flags":effective},j)
   key=48 if effective&1 else 40;before=state["cursors"][key];start=align(before,a)
   subtraction=(CAP-start)&((1<<64)-1);reject=start>CAP or size>subtraction
   placement={"object_index":index,"unit":name,"section_index":j,"section":nm,"cursor_word":key,"cursor_before":before,"alignment":a,"alignment_padding":start-before,"aligned_start":start,"size":size,"unrounded_end":start+size,"cap":CAP,"subtraction_u64":subtraction,"aligned_greater_than_cap":start>CAP,"size_greater_than_remaining":size>subtraction,"reject":reject,"HIA_gate":"f1/b67","HIA_failure_edge":"f1/b68 -> f0/b25","source_f0_u32_on_this_edge":4294967295,"in_inferred_pre_refusal_prefix":state["first_refusal"]is None}
   GATES.append({"profile":label,"unit":name,"section":j,"HIA_block":"f1/b67","predicate":"aligned<=cap AND size<=(cap-aligned) modulo_u64","operands":placement,"result":not reject,"in_inferred_pre_refusal_prefix":state["first_refusal"]is None})
   if reject and state["first_refusal"]is None:state["first_refusal"]=dict(placement)
   state["cursors"][key]=start+size
   state["payload_sum"][key]+=size;state["alignment_sum"][key]+=start-before
   allocs.append(placement);row["placement"]=placement
  if typ==2:
   g(symtab is None,"b71","one_SYMTAB_per_object",{"prior":symtab,"current":j},j)
   g(effective==0,"b73","SYMTAB_flags0",{"flags":effective},j)
   g(entsize==24,"b75","symbol_entry24",{"entry_size":entsize},j)
   g(size>0,"b77","SYMTAB_nonempty",{"size":size},j)
   g(size%24==0,"b79","SYMTAB_size_multiple24",{"size":size},j)
   g(link<cnt,"b82","SYMTAB_link_in_section_table",{"link":link,"count":cnt},j)
   t=hs[link];g(t[1]==3,"b84","SYMTAB_links_STRTAB",{"type":t[1]},j)
   g(t[2]==0,"b85","symbol_STRTAB_flags0",{"flags":t[2]},j)
   g(t[5]>0,"b87","symbol_STRTAB_nonempty",{"size":t[5]},j)
   g(bound(n,t[4],t[5]),"b89","symbol_STRTAB_complete_body",{"offset":t[4],"size":t[5],"object_bytes":n},j)
   g(raw[t[4]]==0,"b91","symbol_STRTAB_first_byte0",{"byte":raw[t[4]]},j)
   ns=size//24
   g(ns<=32768-state["symbols"],"b94","aggregate_symbols<=32768",{"prior":state["symbols"],"count":ns,"remaining":32768-state["symbols"]},j)
   g(info<=ns,"b95","SYMTAB_info<=count",{"info":info,"count":ns},j)
   state["symbols"]+=ns;symtab=j
  g(not(typ==9 and size>0),"b99","no_nonempty_REL_section",{"type":typ,"size":size},j)
  rows.append(row)
 g(symtab is not None,"b44/b102","object_has_one_SYMTAB",{"index":symtab})
 state["sections"]+=cnt
 return {"unit":name,"object_index":index,"whole":pin(raw),"header_hex":raw[:64].hex(),"section_table_offset":off,"section_count":cnt,"section_name_index":strings,"sections":rows,"allocations":allocs,"symtab_index":symtab}
def request_header(q,label):
 gate(32<=len(q)<=33554432,"f0/b2-b5","request32_to33554432",{"bytes":len(q)},label)
 gate(q[:8]==b"HIACGS01"and word(q,24,8)==0,"f0/b6-b9","magic_and_zero_reserved",{"magic_hex":q[:8].hex(),"reserved":word(q,24,8)},label)
 count=word(q,8,8);n=word(q,16,8)
 gate(0<count<=64 and 0<n<=4096 and n<=len(q)-32,"f0/b10-b19","count_and_entry_range",{"count":count,"entry_bytes":n},label)
 gate(n==4 and q[32:36]==b"step","f0/b20-b23","exact_step_entry",{"entry_bytes":n,"entry_hex":q[32:32+n].hex()},label)
 return count,32+n
def replay_request(q,label,build,cold):
 count,pos=request_header(q,label);need(count==64 and len(build["units"])==count,"original64 exactrequestpopulation")
 state={"cursors":{40:4096,48:0},"payload_sum":{40:0,48:0},"alignment_sum":{40:0,48:0},"sections":0,"symbols":0,"first_refusal":None}
 objects=[];joins=[]
 for i,u in enumerate(build["units"]):
  gate(bound(len(q),pos,8),"f1/b2","object_length_word",{"request_bytes":len(q),"offset":pos},label,u["name"],active=state["first_refusal"]is None)
  n=word(q,pos,8);length_offset=pos;pos+=8
  gate(n>=64 and bound(len(q),pos,n),"f1/b5-b8","complete_object_body",{"length":n,"body_offset":pos,"request_bytes":len(q)},label,u["name"],active=state["first_refusal"]is None)
  raw=read(cold/(u["name"]+".o"),{"bytes":u["object_bytes"],"sha256":u["object_sha256"]})
  need(n==len(raw)and q[pos:pos+n]==raw,"entire ordered object body in originalrequest")
  objects.append(sections_and_layout(raw,u["name"],label,i,state,pos))
  joins.append({"index":i,"name":u["name"],"length_offset":length_offset,"body_offset":pos,"body":pin(raw),"entire_equal":True});pos+=n
 need(pos==len(q),"originalrequest complete EOF no suffix")
 gate(pos==len(q),"f1/b3","exact_request_EOF",{"cursor":pos,"request_bytes":len(q)},label,active=state["first_refusal"]is None)
 ro=state["cursors"][40];rw=state["cursors"][48];rounded=align(ro,4096)
 projected=rounded+rw;final_refusal=rounded>CAP or rw>((CAP-rounded)&((1<<64)-1))
 need(ro==4096+state["payload_sum"][40]+state["alignment_sum"][40]and rw==state["payload_sum"][48]+state["alignment_sum"][48],"whole layout sum inverse")
 summary={"source_derived_not_native_PC":True,"objects":count,"sections":state["sections"],"symbols":state["symbols"],"header_bytes":4096,"nonwrite_payload_bytes":state["payload_sum"][40],"write_payload_bytes":state["payload_sum"][48],"nonwrite_section_alignment_bytes":state["alignment_sum"][40],"write_section_alignment_bytes":state["alignment_sum"][48],"unrounded_nonwrite_end":ro,"write_extent":rw,"projected_page_rounded_nonwrite_end":rounded,"projected_image_bytes":projected,"final_page_or_data_guard_rejects_if_reached":final_refusal,"final_guard_actually_reachable_in_source_prefix":state["first_refusal"]is None,"first_source_derived_capacity_refusal":state["first_refusal"],"cap":CAP,"unrounded_extent_deficit":max(0,ro+rw-CAP),"rounded_image_excess":max(0,projected-CAP),"actual_native_instruction_trace_available":False}
 return {"profile":label,"summary":summary,"objects":objects,"exact_request_join":joins}

def audit_candidate(label):
 c=CONFIG[label];native=c["native"];package=c["package"];cold=native/"cold"
 report_raw=read(native/"REPORT.json",c["report"],True);report=js(report_raw)
 build_raw=read(cold/"build.json",c["build"],True);build=js(build_raw)
 pre=js(read(native/"PRE_BUILD_INPUT_BINDING.json",critical=True))
 terminal_raw=read(c["terminal"],critical=True);terminal=js(terminal_raw);observed=js(terminal["output"].encode())
 need(terminal["exit_code"]==report["exit_code"]==c["exit"],"original recorded outer terminal exit")
 need(report["stdout_EOF"]is True and report["stderr_EOF"]is True,"original recorded real pipe EOF both")
 need(brief(observed["report"])==brief(pin(report_raw))and observed["report"]["git_blob_sha"]==pin(report_raw)["git_blob_sha"],"outer terminal bound entire report")
 need(brief(observed["build"])==brief(pin(build_raw))and observed["build"]["git_blob_sha"]==pin(build_raw)["git_blob_sha"],"outer terminal bound entire build")
 need(observed["status"]==report["status"]and observed["elapsed_seconds"]==report["elapsed_seconds"],"terminal status/time joined")
 need(report["original14_limits"]==build["limits"]==LIMITS,"original14caps exactly preserved")
 need(report["original_wall_seconds"]==600 and report["original_per_tool_wall_seconds"]==120 and report["requested_memory_bytes"]==4294967296,"original600/120/4GiB bounds")
 need(report["elapsed_seconds"]<=600 and report["hard_resource_qualification"]is False and report["aggregate_cgroup_enforced"]is False,"original bounded local diagnostic only")
 need(report["local_resources"]["nice"]==0 and report["local_resources"]["RLIMIT_CPU"]==[-1,-1],"original nice0 and unlimited native CPU")
 need(report["source"]==c["runtime"],"exact runtime declared by original wrapper")
 need(pre["whole_inputs_before"]==report["whole_inputs_before"]and len(report["whole_inputs_before"])==116,"all original116 inputs pre/post record identity")
 for name,w in report["whole_inputs_before"].items():
  read(name,w,Path(name).suffix==".py")
  need(CENSUS[name]["physical_fields"]==w["physical_fields"],"all recorded input physical identities still exact")
 pb=read(package/"PROFILE.json",c["profile"],True);profile=js(pb)
 need(profile["source_counts"]==c["counts"]and profile["original14_limits"]==LIMITS,"exact completeprofile population andcaps")
 need(profile["original_supervised_gate"]=={"memory_max_bytes":4294967296,"timeout_seconds":600},"original profile supervisor declaration unchanged")
 need(profile["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120},"complete original65 calls")
 wanted={**profile["files"],profile["builder"]["path"]:profile["builder"],profile["stack_inspector"]["path"]:profile["stack_inspector"]}
 need(len(wanted)==112 and {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(wanted)|{"PROFILE.json"},"all and only113 package input files")
 for name,w in wanted.items():read(package/name,w)
 builder_raw=read(package/profile["builder"]["path"],{"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"},True)
 B=types.ModuleType("readonly_original_builder_"+label);B.__file__=str(package/profile["builder"]["path"]);exec(compile(builder_raw,B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==LIMITS and B.COMPILER==TOOLS["compiler"]["sha256"]and B.LINKER==TOOLS["linker"]["sha256"],"whole original builder limits/tool pins")
 sroot=package/"source82/tools/current_runtime/source";manifest_raw=read(sroot/"manifest.json",critical=True);manifest=js(manifest_raw)
 def bind(p,expected=None):
  data=read(p)
  if expected is not None:need(hashlib.sha256(data).hexdigest()==expected,"original source callback exact SHA")
  return data
 runtime,units,summary=B.check_sources(manifest,sroot,bind)
 need(brief(pin(runtime))==c["runtime"]and len(units)==64,"entire original source checker runtime/64")
 for k,v in summary.items():need(build[k]==v,"original complete source summary "+k)
 need(read(cold/"runtime.hepta")==runtime and read(cold/"manifest.json")==manifest_raw,"entire emitted source/manifest exact")
 need(len(build["units"])==64 and len(build["processes"])==65 and build["objects_reused"]is False,"actual original64compiler+one linker records")
 source_rows=[]
 for i,((entry,raw,parsed),u,p)in enumerate(zip(units,build["units"],build["processes"][:64])):
  name=entry["name"];copied=read(cold/(name+".hepta"));obj=read(cold/(name+".o"));err=read(cold/(name+".stderr"),critical=True)
  need(u["name"]==p["name"]==name and copied==raw,"whole compiled source ordered tuple")
  need(pin(raw)["sha256"]==entry["sha256"]==u["source_sha256"]and brief(pin(raw))=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]},"compiler original input body")
  need(brief(pin(obj))=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]}=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]},"actual64 original stdout object bytes")
  need(len(obj)<=LIMITS["object_bytes"]and obj[:7]==b"\x7fELF\x02\x01\x01"and struct.unpack_from("<HH",obj,16)==(1,62),"full perobject bound and exact ELF target")
  need(not err and brief(pin(err))=={"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]},"original complete empty compiler stderr")
  need(p["exit_code"]==0 and u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0,"actual recorded successful compilation")
  need(all(u[k]==parsed[k]for k in("functions","blocks","instructions")),"original perunit source budgets exact")
  source_rows.append({"index":i,"name":name,"package_path":entry["path"],"source":pin(raw),"object":pin(obj),"counts":{k:parsed[k]for k in("functions","blocks","instructions")},"declared_and_defined_functions":len(parsed["signatures"]),"source_and_object_bodies_equal_original_process":True})
 for p in build["processes"]:
  need(p["started"]is True and p["stdout_EOF"]is True and p["stderr_EOF"]is True and not p.get("timed_out",False)and p["elapsed_seconds"]<=120,"all65 started/EOF/bounds observed")
 need(build["compiler_sha256"]==TOOLS["compiler"]["sha256"]and build["linker_sha256"]==TOOLS["linker"]["sha256"],"original exact tools")
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
  tool=read(cold/"toolchain"/name,TOOLS[role]);need(tool==read(ART/"native/result/cold/toolchain"/name,TOOLS[role]),"full captured tool snapshot")
 request=read(cold/"link.request.bin");last=build["processes"][-1]
 need(last["name"]=="link"and brief(pin(request))=={"bytes":last["input_bytes"],"sha256":last["input_sha256"]},"exact original linker input/body")
 err=read(cold/"link.stderr",critical=True);need(not err and brief(pin(err))=={"bytes":last["stderr_bytes"],"sha256":last["stderr_sha256"]},"original full linker stderr")
 bout=read(native/"builder.stdout",report["builder_stdout"],True);berr=read(native/"builder.stderr",report["builder_stderr"],True)
 stack=build["stack"];need(stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and stack["required_stack_bytes"]==stack["maximum_path_bytes"]+4096<=LIMITS["stack_bytes"],"recorded original independent stack bounds")
 if label=="d964":
  linkout=read(cold/"link.stdout",critical=True)
  need(build["status"]=="FAIL"and build["error"]=="native tool refused: link"and last["exit_code"]==2,"preserve actual link2 failure")
  need(not linkout and brief(pin(linkout))=={"bytes":last["stdout_bytes"],"sha256":last["stdout_sha256"]}and not(cold/"heptatorch").exists(),"original zero linkstdout and no image")
  need(not bout and js(berr)=={"status":"FAIL","error":"native tool refused: link"},"original builder stderr failure")
  need(observed["image"]is None,"no image in original terminal")
 else:
  need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and last["exit_code"]==0 and build["all_inputs_unchanged"]is True and report["whole_inputs_after_equal"]is True,"original successful positive control")
  need(not berr and js(bout)["native_sha256"]==build["native_sha256"],"original success stdout joined")
  image=read(cold/"heptatorch",{"bytes":16769024,"sha256":"7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a"})
  need(brief(pin(image))=={"bytes":last["stdout_bytes"],"sha256":last["stdout_sha256"]}=={"bytes":build["native_bytes"],"sha256":build["native_sha256"]}==brief(observed["image"]),"entire positive image joined to original process")
  for p,w in build["inputs"].items():read(p,w)
 layout=replay_request(request,label,build,cold)
 result={"profile":label,"source_counts":summary,"whole_original_source_files":source_rows,"whole_package_members":113,"pre_bound_physical_inputs":116,"actual_process_count":65,"original_processes":build["processes"],"original_outer_terminal":terminal,"original_outer_status":report["status"],"original_outer_exit":report["exit_code"],"original_outer_stdout_EOF":report["stdout_EOF"],"original_outer_stderr_EOF":report["stderr_EOF"],"original_outer_wall":report["elapsed_seconds"],"original_linker_exit":last["exit_code"],"original_limits":LIMITS,"actual_original_stack":stack,"request":pin(request),"build":pin(build_raw),"outer_report":pin(report_raw),"package_profile":pin(pb),"layout":layout}
 del runtime,units,request,B;gc.collect()
 return result
def toolchain_provenance():
 root=ART/"toolchain/build";raw=read(root/"build.json",critical=True);b=js(raw)
 need(b["status"]=="PASS_NEW_NATIVE_PAGE_STACK_BUILD"and b["actual_native_processes"]==4 and b["all_complete_inputs_unchanged"]is True,"fixed source/binary original provenance")
 need(b["candidate_source"]==brief(pin(read(LINK_SOURCE)))and b["products"]["candidate"]["sha256"]==TOOLS["linker"]["sha256"],"complete fixed source/binary record")
 records={}
 for label in("compile-candidate","link-candidate"):
  p=root/"processes"/label
  data={name:read(p/name,critical=True)for name in("request.json","terminal.json","input.bin","stdout.bin","stderr.bin","actual-exe.bin","birth.proc-stat.bin")}
  t=js(data["terminal.json"]);r=js(data["request.json"])
  need(t in b["processes"]and t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and not t["timed_out"]and t["elapsed_seconds"]<=120,"actual original toolchain terminal")
  need(r["started"]is False and r["exit_code"]is None and r["stdout_EOF"]is False and r["stderr_EOF"]is False,"initial request distinct from terminal")
  for role,file in(("input","input.bin"),("stdout","stdout.bin"),("stderr","stderr.bin"),("actual_proc_exe","actual-exe.bin"),("birth","birth.proc-stat.bin")):
   need(brief(pin(data[file]))==t[role],"whole original toolchain "+role)
  need(t["actual_executable_observed"]and not data["stderr.bin"],"original actual-exe observation and empty stderr")
  records[label]={"terminal":t,"raw_body_pins":{k:pin(v)for k,v in data.items()}}
  if label=="compile-candidate":src=data["input.bin"];obj=data["stdout.bin"];need(src==read(LINK_SOURCE),"fixed full linker HIA compiled originally")
  else:
   need(data["input.bin"]==b"HIASTKL1"+struct.pack("<3Q",1,2,0)+b"f0"+struct.pack("<Q",len(obj))+obj,"whole original retained bridge request exactjoin")
   need(data["stdout.bin"]==read(ART/"native/result/cold/toolchain/stack-linker-session",TOOLS["linker"]),"fixed full linker binary original output exact")
 return {"original_build":pin(raw),"processes":records,"no_toolchain_execution_this_review":True}

def positive_image(layout,fns):
 c=CONFIG["3d"];cold=c["native"]/"cold";image=read(cold/"heptatorch")
 s=layout["summary"];need(s["first_source_derived_capacity_refusal"]is None and s["projected_image_bytes"]==len(image)==16769024,"same derived model exactly predicts old successful length")
 need(s["write_extent"]==0,"fixed positive has no allocated writable extent")
 eh=struct.unpack_from("<16sHHIQQQIHHHHHH",image)
 need(eh[0]==b"\x7fELF\x02\x01\x01"+bytes(9)and eh[1:]==(2,62,1,4194480,64,0,0,64,56,2,0,0,0),"actual fixed ELF executable header")
 ph=[struct.unpack_from("<IIQQQQQQ",image,64+i*56)for i in range(2)]
 need(ph==[(1,5,0,4194304,4194304,len(image),len(image),4096),(1685382481,6,0,0,0,0,0,16)],"actual PT_LOAD/GNU_STACK matches fixed f6")
 placements={(o["unit"],a["section_index"]):a for o in layout["objects"]for a in o["allocations"]}
 tables={};definitions={};symbols_total=0
 for o in layout["objects"]:
  name=o["unit"];raw=read(cold/(name+".o"));rows=o["sections"];st=rows[o["symtab_index"]];strings=rows[st["link"]];sb=raw[strings["offset"]:strings["offset"]+strings["size"]];syms=[]
  for at in range(st["offset"],st["offset"]+st["size"],24):
   sn,info,other,ndx,val,size=struct.unpack_from("<IBBHQQ",raw,at);need(sn<len(sb),"whole old symbol name in stringtable");end=sb.find(b"\0",sn);need(end>=sn,"complete old symbol name")
   name_s=sb[sn:end].decode();item={"name":name_s,"info":info,"other":other,"section":ndx,"value":val,"size":size};syms.append(item)
   if info==18 and ndx:
    need((name,ndx)in placements,"old function symbol has allocated section");a=placements[(name,ndx)];need(val+size<=a["size"],"old symbol bounded in actual section")
    address=4194304+a["aligned_start"]+val;need(name_s not in definitions,"complete old defined function names unique");definitions[name_s]=address
  tables[name]=syms;symbols_total+=len(syms)
 proofs=[];unchanged=0;patch_bytes=0;zero_padding=0;prior=4096
 for o in layout["objects"]:
  name=o["unit"];raw=read(cold/(name+".o"));syms=tables[name];bysection={}
  for sr in o["sections"]:
   if sr["type"]!=4:continue
   need(sr["entry_size"]==24 and sr["size"]%24==0 and sr["link"]==o["symtab_index"],"old full RELA descriptor")
   target=sr["info"];need((name,target)in placements,"old relocation target allocated")
   a=placements[(name,target)];rows=[]
   for off in range(sr["offset"],sr["offset"]+sr["size"],24):
    pos,ri,addend=struct.unpack_from("<QQq",raw,off);kind=ri&0xffffffff;si=ri>>32
    need(kind==4 and 0<si<len(syms)and pos+4<=a["size"],"fixed old actual PLT32 relocation complete")
    sym=syms[si]
    if sym["section"]:
     need((name,sym["section"])in placements,"defined target section");target_addr=4194304+placements[(name,sym["section"])]["aligned_start"]+sym["value"]
    else:
     need(sym["name"]in definitions,"old complete undefined call resolves");target_addr=definitions[sym["name"]]
    place=4194304+a["aligned_start"]+pos;expected=target_addr+addend-place
    need(-(1<<31)<=expected<(1<<31),"same source f5 signed32 call range");actual=struct.unpack_from("<i",image,a["aligned_start"]+pos)[0]
    need(actual==expected,"entire old PLT32 actual value equals full object/source layout")
    rows.append({"offset":pos,"type":kind,"symbol":sym["name"],"addend":addend,"target_address":target_addr,"place_address":place,"actual_signed32":actual,"expected_signed32":expected})
   bysection[target]=rows
  for a in o["allocations"]:
   sr=o["sections"][a["section_index"]];need(sr["type"]==1 and a["cursor_word"]==40,"positive fixed actual text-only layout")
   start=a["aligned_start"];size=a["size"];data=raw[sr["offset"]:sr["offset"]+size];cursor=0
   rows=sorted(bysection.get(a["section_index"],[]),key=lambda r:r["offset"])
   for rr in rows:
    at=rr["offset"];need(at>=cursor,"old relocation byte ranges disjoint")
    need(image[start+cursor:start+at]==data[cursor:at],"old entire non-relocated text interval matches object");unchanged+=at-cursor;cursor=at+4;patch_bytes+=4
   need(image[start+cursor:start+size]==data[cursor:],"old entire final text interval matches object");unchanged+=size-cursor
   need(image[prior:start]==bytes(start-prior),"all inter-object image alignment bytes zero");zero_padding+=start-prior;prior=start+size
   proofs.append({"unit":name,"section":a["section_index"],"image_offset":start,"size":size,"source_body":pin(data),"complete_unchanged_intervals_equal":True,"relocations":rows})
 need(image[prior:]==bytes(len(image)-prior),"all final page padding zero");zero_padding+=len(image)-prior
 need(unchanged+patch_bytes+zero_padding+4096==len(image),"complete old image body coverage")
 # Parse literal source records only; this is not a general HIA evaluator.
 prefix=fns["f6"].decode().split('  v545:u64 = call(v1,v14) {"function":"f13"}')[0]
 values={};literal=bytearray(4096);stores=[]
 for line in prefix.splitlines():
  m=re.fullmatch(r'  (v[0-9]+):u64 = const\(\) \{"value":([0-9]+)\}',line)
  if m:values[m[1]]=int(m[2]);continue
  m=re.fullmatch(r'  v[0-9]+:u64 = call\(v0,(v[0-9]+),(v[0-9]+),(v[0-9]+)\) \{"function":"f14"\}',line)
  if m:
   at,val,n=(values[k]for k in m.groups());need(at+n<=4096 and 0<n<=8,"fixed literal header store bounded")
   body=val.to_bytes(8,"little")[:n];literal[at:at+n]=body;stores.append({"offset":at,"bytes":n,"little_endian_hex":body.hex()})
  else:need(line.startswith("fn ")or line.startswith("block "),"all literal-prefix lines accounted without VM")
 dynamic=[(96,8),(104,8),(875,4),(1357,4),(372,8),(248,4),(305,4),(317,4),(353,4)]
 mask=bytearray(b"\1"*4096)
 for at,n in dynamic:mask[at:at+n]=bytes(n)
 need(all(image[i]==literal[i]for i in range(4096)if mask[i]),"all fixed literal header/startup bytes and unused header padding")
 need(word(image,96,8)==len(image)==word(image,104,8),"actual full image program extent")
 step=definitions["step"]-4194304;need(struct.unpack_from("<i",image,875)[0]==step-879,"actual fixed startup step displacement")
 stack=js(read(cold/"build.json"))["stack"];exact=stack["maximum_path_bytes"]+4096;rounded=align(exact,4096)
 need(word(image,372,8)==exact and word(image,248,4)==rounded+8192 and word(image,305,4)==rounded+8192 and word(image,317,4)==rounded and word(image,353,4)==rounded+4096,"original source page-stack header fields")
 return {"whole_image":pin(image),"ELF_header":list(eh[1:]),"program_headers":[list(p)for p in ph],"complete_fixed_literal_source_stores":stores,"header_actual_base64":base64.b64encode(image[:4096]).decode(),"sections":proofs,"nonrelocated_text_equal_bytes":unchanged,"relocation_count":patch_bytes//4,"relocation_equal_bytes":patch_bytes,"all_alignment_and_tail_zero_bytes":zero_padding,"header_bytes":4096,"header_entropy_displacement_at1357_hex":image[1357:1361].hex(),"header_entropy_displacement_target_not_rederived_here":True,"coverage_bytes":unchanged+patch_bytes+zero_padding+4096,"layout_image_length_equal":True,"this_is_not_new_MACHINE_or_application_qualification":True}
def negative_controls():
 raw=read(CONFIG["d964"]["native"]/"cold/rng03.o");off=word(raw,40,8);cnt=word(raw,60,2);hs=[struct.unpack_from("<IIQQQQIIQQ",raw,off+64*i)for i in range(cnt)];sym=next(i for i,s in enumerate(hs)if s[1]==2);stridx=hs[sym][6]
 cases=[("bad_magic",0,b"\0","b9"),("bad_osabi",7,b"\1","b10/b12"),("bad_abiversion",8,b"\1","b14"),("bad_type",16,struct.pack("<H",2),"b17"),("entry_nonzero",24,struct.pack("<Q",1),"b18"),("phoff_nonzero",32,struct.pack("<Q",64),"b20"),("elf_flags",48,struct.pack("<I",1),"b23"),("ehsize",52,struct.pack("<H",63),"b24"),("phnum",56,struct.pack("<H",1),"b26"),("shentsize",58,struct.pack("<H",63),"b28"),("shnum0",60,struct.pack("<H",0),"b31"),("shstr_oob",62,struct.pack("<H",cnt),"b34"),("shoff_under64",40,struct.pack("<Q",63),"b36"),("shoff_truncated",40,struct.pack("<Q",len(raw)-64),"b38"),("null_header_nonzero",off,b"\1","b45/b47/b48"),("text_body_outside",off+64+24,struct.pack("<Q",len(raw)),"b52"),("alignment3",off+64+48,struct.pack("<Q",3),"b54"),("alignment8192",off+64+48,struct.pack("<Q",8192),"b54"),("writable_exec",off+64+8,struct.pack("<Q",7),"b64"),("alloc_flag_unknown",off+64+8,struct.pack("<Q",14),"b64"),("exec_nobits",off+64+4,struct.pack("<I",8),"b64"),("sym_flags",off+64*sym+8,struct.pack("<Q",1),"b73"),("sym_entsize",off+64*sym+56,struct.pack("<Q",23),"b75"),("sym_size0",off+64*sym+32,struct.pack("<Q",0),"b77"),("sym_link_oob",off+64*sym+40,struct.pack("<I",cnt),"b82"),("str_wrong_type",off+64*stridx+4,struct.pack("<I",1),"b84"),("str_flags",off+64*stridx+8,struct.pack("<Q",1),"b85"),("str_firstbyte",hs[stridx][4],b"\1","b91"),("sym_info_oob",off+64*sym+44,struct.pack("<I",hs[sym][5]//24+1),"b95")]
 results=[]
 for name,at,replacement,wanted in cases:
  x=bytearray(raw);before=bytes(x[at:at+len(replacement)]);x[at:at+len(replacement)]=replacement;start=len(GATES)
  state={"cursors":{40:4096,48:0},"payload_sum":{40:0,48:0},"alignment_sum":{40:0,48:0},"sections":0,"symbols":0,"first_refusal":None}
  try:sections_and_layout(bytes(x),"rng03","negative:"+name,0,state)
  except Refusal as e:
   reason=str(e);need("f1/"+wanted in reason,"negative exact intended source guard "+name)
  else:raise Refusal("negative accepted "+name)
  trace=GATES[start:];del GATES[start:]
  results.append({"name":name,"kind":"pure in-memory ELF/parser guard refusal; no native/model execution","base":pin(raw),"offset":at,"before_hex":before.hex(),"after_hex":replacement.hex(),"mutated_whole":pin(bytes(x)),"expected_source_guard":"f1/"+wanted,"actual_reason":reason,"guard_trace":trace})
 arithmetic=[]
 for n,a in[(0,1),(4096,16),(16776096,16),(16731576,16),(CAP,4096),(CAP+1,4096),(16821736,4096)]:
  result=align(n,a);need(result==((n+a-1)//a)*a,"exact f11 unsigned align in admitted domain")
  arithmetic.append({"input":n,"alignment":a,"result":result})
 for shift,wanted in((44512,False),(44528,True)):
  end=16776096-shift+45640;ok=end<=CAP and align(end,4096)<=CAP;need(ok is wanted,"nearest fixed-owner16-aligned threshold")
  arithmetic.append({"pre_owner_cursor_reduction":shift,"final_end":end,"page_rounded":align(end,4096),"cap_accepts":ok})
 return {"source_mutation_refusals":results,"refusals":len(results),"exact_arithmetic_boundaries":arithmetic}

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertion-enabled pure reader")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(30,30))
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("own60-second read-only review deadline")));signal.alarm(60)
 need(not OUT.exists(),"new read-only review execution identity");OUT.mkdir(parents=True)
 started=time.monotonic();cpu=time.process_time();report={"schema":"heptatorch.currentd964.link-capacity.independent-readback.v1","status":"STARTED","native_tool_executions":0,"VM_executions":0,"source_parser_only":True,"hard_resource_qualification":False,"native_application_qualification":False,"new_machine_qualification":False,"original14_limits":LIMITS,"own_read_only_limits":{"CPU_seconds":30,"wall_seconds":60,"address_space_bytes":536870912}}
 try:
  read(Path(__file__).resolve(),critical=True)
  fns=bind_linker_source();provenance=toolchain_provenance();d=audit_candidate("d964");old=audit_candidate("3d");positive=positive_image(old["layout"],fns);negative=negative_controls()
  ds=d["layout"]["summary"];osum=old["layout"]["summary"]
  need(ds["nonwrite_payload_bytes"]==16817171 and ds["nonwrite_section_alignment_bytes"]==469 and ds["unrounded_nonwrite_end"]==16821736 and ds["write_extent"]==0,"exact entire d964 extent")
  first=ds["first_source_derived_capacity_refusal"]
  need(first["object_index"]==63 and first["unit"]=="owners"and first["section_index"]==1 and first["aligned_start"]==16776096 and first["size"]==45640 and first["subtraction_u64"]==1120,"first source-derived exact owners refusal")
  need(ds["unrounded_extent_deficit"]==44520 and ds["rounded_image_excess"]==45056,"raw/page gap separately bound")
  need(ds["final_guard_actually_reachable_in_source_prefix"]is False,"f0 page-size guard not reached after f1 refusal")
  need(osum["unrounded_nonwrite_end"]==16768840 and osum["projected_image_bytes"]==16769024 and osum["write_extent"]==0 and positive["layout_image_length_equal"],"old3d exact positive control")
  unitdiff=[]
  for x,y in zip(d["layout"]["objects"],old["layout"]["objects"]):
   need(x["unit"]==y["unit"],"whole64 ordered comparison")
   a=x["allocations"];b=y["allocations"];need(len(a)==len(b)==1 and a[0]["section"]==b[0]["section"]==".text","same complete64 allocation topology")
   unitdiff.append({"name":x["unit"],"d964_object":x["whole"],"3d_object":y["whole"],"object_identical":x["whole"]==y["whole"],"d964_text_bytes":a[0]["size"],"3d_text_bytes":b[0]["size"],"text_delta":a[0]["size"]-b[0]["size"],"d964_alignment":a[0]["alignment_padding"],"3d_alignment":b[0]["alignment_padding"]})
  gap={"raw_extent_deficit":44520,"page_rounded_excess":45056,"same_unmodified_owner_size":45640,"latest_allowed16_aligned_owner_start":(CAP-45640)//16*16,"required_prior_cursor_reduction_with_fixed_owner":44528,"fixed_owner_end_at_threshold":16777208,"fixed_owner_threshold_final_padding":8,"original_page_limit_unchanged":CAP,"all64_text_delta_vs3d":sum(r["text_delta"]for r in unitdiff),"alignment_delta_vs3d":3,"this_arithmetic_does_not_guarantee_any_source_transform_saves_these_bytes":True}
  original_outputs=[]
  for label,c in CONFIG.items():
   for name,path in(("REPORT.json",c["native"]/"REPORT.json"),("build.json",c["native"]/"cold/build.json"),("PRE_BUILD_INPUT_BINDING.json",c["native"]/"PRE_BUILD_INPUT_BINDING.json"),("EXECUTOR_TERMINAL.json",c["terminal"]),("PROFILE.json",c["package"]/"PROFILE.json")):
    original_outputs.append(put("original/"+label+"/"+name,read(path)))
  outputs=[
   put("source/candidate-linker.hepta",read(LINK_SOURCE)),
   put("COMPLETE_LINKER_SOURCE_LAYOUT_DERIVATION.json",SOURCE_PROOF),
   put("COMPLETE_ORIGINAL_TOOLCHAIN_PROVENANCE.json",provenance),
   put("COMPLETE_ORIGINAL_SOURCE_AND_PROCESS_JOINS.json",{"d964":{k:v for k,v in d.items()if k!="layout"},"old3d":{k:v for k,v in old.items()if k!="layout"}}),
   put("COMPLETE_SECTION_LAYOUTS.json",{"d964":d["layout"],"old3d":old["layout"],"per_unit_differences":unitdiff,"gap":gap}),
   put("COMPLETE_SOURCE_DERIVED_GUARD_TRACE.json",{"note":"Direct source-derived structural predicates, not a native/VM trace. All predicates after the first capacity refusal are marked outside the inferred prefix.","trace":GATES}),
   put("COMPLETE_OLD3D_IMAGE_LAYOUT_AND_CALL_READBACK.json",positive),
   put("COMPLETE_IN_MEMORY_REFUSAL_CONTROLS.json",negative)]
  # Seal actual inputs with a second complete read, exact integer physical fields retained.
  for name,row in list(CENSUS.items()):
   read(name,row);need(CENSUS[name]==row,"final whole input unchanged")
  outputs.append(put("COMPLETE_INPUT_CENSUS.json",{"schema":"heptatorch.currentd964.capacity.complete-input-census.v1","files":list(CENSUS.values()),"count":len(CENSUS),"total_bytes":sum(x["bytes"]for x in CENSUS.values()),"critical_paths":sorted(CRITICAL),"all_whole_second_reads_equal":True}))
  need(time.monotonic()-started<60 and time.process_time()-cpu<30,"own read-only review final bounds")
  report.update(status="PASS_READONLY_LINK_CAPACITY_CAUSE_AND_OLD3D_CONTROL",d964=ds,old3d=osum,gap=gap,original_native_outcomes_preserved={"d964":{"compiler_successes":64,"link_exit":2,"link_stdout_bytes":0,"link_stderr_bytes":0,"whole_original_processes":65,"outer_exit":1,"image_absent":True},"old3d":{"compiler_successes":64,"link_exit":0,"image":positive["whole_image"],"whole_original_processes":65,"outer_exit":0}},original_source_population={"d964":CONFIG["d964"]["counts"],"old3d":CONFIG["3d"]["counts"]},exact113_packages=2,complete_original_input_physical_joins=232,whole_old_image_text_and_relocation_readback={"calls":positive["relocation_count"],"body_covered_bytes":positive["coverage_bytes"],"literal_header_entropy_patch_target_not_rederived":True},first_refusal_inference_is_not_an_observed_native_PC=True,original_stack_not_a_linker_image_cap_failure=True,negative_controls=negative["refusals"],outputs=outputs+original_outputs)
 except BaseException:
  report.update(status="FAIL_READONLY_REVIEW",error=traceback.format_exc())
 finally:
  report.update(own_wall_seconds=time.monotonic()-started,own_CPU_seconds=time.process_time()-cpu,assertions=ASSERTIONS,input_files=len(CENSUS),input_bytes=sum(r["bytes"]for r in CENSUS.values()),resource_usage_maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  result=put("REPORT.json",report);signal.alarm(0)
  print(json.dumps({"status":report["status"],"report":result,"assertions":ASSERTIONS,"wall_seconds":report["own_wall_seconds"],"CPU_seconds":report["own_CPU_seconds"],"error":report.get("error")},sort_keys=True),flush=True)
 return int(report["status"]!="PASS_READONLY_LINK_CAPACITY_CAUSE_AND_OLD3D_CONTROL")
if __name__=="__main__":raise SystemExit(main())
