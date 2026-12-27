"""Independent complete typed and constant-value projection of the original four-instruction proof."""
import hashlib,json,re
NAME="typedclone2711_previous_tensor_row_release"
N=r"[A-Za-z_][A-Za-z_0-9]*"
OLD='  supported_kind:bool = bool.or(prior_supported_kind,binary_kind_selected)\n'
NEW='  norm_previous_supported_kind:bool = bool.or(prior_supported_kind,binary_kind_selected)\n  norm_first_kind:u64 = const() {"value":20}\n  norm_kind_distance:u64 = int.sub.wrap(v16,norm_first_kind)\n  norm_selected_kind:bool = compare.le(norm_kind_distance,v28)\n  supported_kind:bool = bool.or(norm_previous_supported_kind,norm_selected_kind)\n'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def normal(raw):
 text=raw.decode();head=text[:text.index("\nblock ")];ms=list(re.finditer(r"(?m)^block ("+N+r")\(([^\n]*)\)\n",text));rows=[];duplicates=[]
 for i,m in enumerate(ms):
  end=ms[i+1].start()if i+1<len(ms)else len(text)-4;lines=text[m.end():end].splitlines()
  ps=[]if not m[2]else[x.split(":")for x in m[2].split(",")];env={n:("variable",n,t)for n,t in ps};literals={};ops=[];kept=[]
  for line in lines[:-1]:
   z=re.fullmatch(r"  ("+N+r"):("+N+r") = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line);need(z is not None,"whole instruction")
   dest,typ,op=z[1],z[2],z[3];args=[]if not z[4]else z[4].split(",");attrs=json.loads(z[5])if z[5]else{};need(all(x in env for x in args),"same-block dominance")
   if op=="const":
    need(typ=="u64"and not args and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<2**64,"pure u64 constant")
    key=(typ,attrs["value"]);env[dest]=("constant",typ,attrs["value"])
    if key in literals:duplicates.append(dict(block=m[1],removed_name=dest,first_name=literals[key],literal=str(attrs["value"])))
    else:literals[key]=dest;kept.append((dest,typ,str(attrs["value"])))
   else:
    ops.append((dest,typ,op,tuple(env[a]for a in args),attrs));env[dest]=("variable",dest,typ)
  last=lines[-1];j=re.fullmatch(r"  jump ("+N+r")\(([^)]*)\)",last);b=re.fullmatch(r"  branch ("+N+r") ("+N+r")\(([^)]*)\) ("+N+r")\(([^)]*)\)",last);r=re.fullmatch(r"  ret\(([^)]*)\)",last)
  def values(s):return []if not s else[env[n]for n in s.split(",")]
  if j:term=("jump",j[1],values(j[2]))
  elif b:term=("branch",env[b[1]],b[2],values(b[3]),b[4],values(b[5]))
  else:need(r is not None,"whole terminator");term=("return",values(r[1]))
  rows.append(dict(label=m[1],parameters=ps,unique_constants=kept,all_nonconstant_instructions=ops,terminator=term))
 return dict(header=head,blocks=rows),duplicates
def verify(before,after,signatures,original_before,original_after,original_verifier):
 need(pin(original_before)==dict(bytes=22686,sha256="7cd380781fccc647b93bb1bc809a1414c475e9c03dc219d467028bf92e2664a8"),"fixed original before")
 need(pin(original_after)==dict(bytes=22950,sha256="372579b66356ed4e3cb60d24cff445df19267afa28eba298583d6b62b92dc8b6"),"fixed original after")
 need(pin(before)==dict(bytes=22332,sha256="d8868c0e126d5470e76b1a6504c1a2446cf8a21b06926db30c8deb4833e8311b"),"complete CDE target preimage")
 need(before.count(OLD.encode())==1 and after.count(NEW.encode())==1 and after.replace(NEW.encode(),OLD.encode(),1)==before,"one four-instruction span; all other bytes unchanged")
 original=original_verifier.verify(original_before,original_after,signatures)
 typed={k:original_verifier.typed(v,signatures)for k,v in dict(original_before=original_before,original_after=original_after,current_before=before,current_after=after).items()}
 nb,db=normal(original_before);na,da=normal(original_after);cb,dupb=normal(before);ca,dupa=normal(after)
 need(nb==cb and na==ca,"whole function normalized instructions/CFG/literals and ordered effects identical")
 need(db==da and len(db)==8 and not dupb and not dupa,"exact original eight duplicate constants; no new constant edit")
 need(typed["original_before"]["instructions"]-typed["current_before"]["instructions"]==8 and typed["original_after"]["instructions"]-typed["current_after"]["instructions"]==8,"eight pure constants only")
 need(typed["current_after"]["instructions"]-typed["current_before"]["instructions"]==4,"same four new pure instructions")
 need(typed["current_before"]["blocks"]==typed["current_after"]["blocks"]and typed["current_before"]["calls"]==typed["current_after"]["calls"],"whole CFG and ordered calls unchanged")
 need('  v28:u64 = const() {"value":1}\n'in before.decode(),"same-block dominating one literal")
 return dict(status="PASS_STATIC_CDE_FOUR_INSTRUCTION_RETENTION_COMPOSITION",before=pin(before),after=pin(after),delta_instructions=4,blocks_unchanged=typed["current_before"]["blocks"],ordered_call_sites_unchanged=len(typed["current_before"]["calls"]),exact_additional_kinds=[20,21],original_domain_proof=original,original_eight_constant_projections=db,whole_normalized_before_equal=True,whole_normalized_after_equal=True,original_release_then_constant_projection_equals_constant_projection_then_release=True,all_other_bytes_identical=True,compiler_executed=False,native_executed=False)
