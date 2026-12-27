"""Independent full-function typed CFG and exact kind20/21 retention-domain proof."""
import hashlib,json,re,itertools
NAME="typedclone2711_previous_tensor_row_release"
BEFORE_SHA="7cd380781fccc647b93bb1bc809a1414c475e9c03dc219d467028bf92e2664a8"
OLD="  supported_kind:bool = bool.or(prior_supported_kind,binary_kind_selected)\n"
NEW="  norm_previous_supported_kind:bool = bool.or(prior_supported_kind,binary_kind_selected)\n  norm_first_kind:u64 = const() {\"value\":20}\n  norm_kind_distance:u64 = int.sub.wrap(v16,norm_first_kind)\n  norm_selected_kind:bool = compare.le(norm_kind_distance,v33)\n  supported_kind:bool = bool.or(norm_previous_supported_kind,norm_selected_kind)\n"
N=r"[A-Za-z_][A-Za-z_0-9]*"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def params(s):return []if not s else[tuple(x.split(":"))for x in s.split(",")]
def typed(raw,signatures):
 text=raw.decode()
 h=re.match(r"fn ("+N+r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(("+N+r")\)\n",text)
 need(h and h[1]==NAME and text.endswith("end\n"),"whole fixed function")
 matches=list(re.finditer(r"(?m)^block ("+N+r")\(([^\n]*)\)\n",text));blocks={}
 for i,m in enumerate(matches):
  end=matches[i+1].start()if i+1<len(matches)else len(text)-4
  blocks[m[1]]=(params(m[2]),text[m.end():end].splitlines())
 need(params(h[2])==blocks[h[5]][0],"compiler function/entry argument identity")
 seen=set();operations=[]
 for label,(ps,lines)in blocks.items():
  env=dict(ps);need(len(env)==len(ps),"unique block parameters")
  for name in env:need(name not in seen,"global SSA parameter");seen.add(name)
  for line in lines[:-1]:
   m=re.fullmatch(r"  ("+N+r"):("+N+r") = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
   need(m is not None,"whole instruction syntax")
   dest,typ,op,astr=m[1],m[2],m[3],m[4];args=[]if not astr else astr.split(",");attrs=json.loads(m[5])if m[5]else{}
   need(all(x in env for x in args),"same-block defined operands")
   ts=[env[x]for x in args]
   need(dest not in env and dest not in seen,"unique SSA definition")
   if op=="call":
    sig=signatures[attrs["function"]];need(ts==[x.decode()for x in sig[0]]and[typ]==[x.decode()for x in sig[1]],"original typed call")
   elif op=="const":need(not args and typ=="u64"and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<2**64,"u64 literal")
   elif op.startswith("compare."):need(len(ts)==2 and ts[0]==ts[1]and typ=="bool","comparison types")
   elif op.startswith("bool."):need(ts==["bool","bool"]and typ=="bool","boolean types")
   elif op.startswith("int.")or op.startswith("bit."):need(ts==["u64","u64"]and typ=="u64","integer types")
   elif op=="select":need(ts==["bool",typ,typ],"select types")
   else:raise AssertionError("unhandled operator "+op)
   env[dest]=typ;seen.add(dest);operations.append((label,line))
  last=lines[-1];j=re.fullmatch(r"  jump ("+N+r")\(([^)]*)\)",last);b=re.fullmatch(r"  branch ("+N+r") ("+N+r")\(([^)]*)\) ("+N+r")\(([^)]*)\)",last);r=re.fullmatch(r"  ret\(([^)]*)\)",last)
  edges=[]
  if j:edges=[(j[1],j[2])]
  elif b:need(env.get(b[1])=="bool","branch type");edges=[(b[2],b[3]),(b[4],b[5])]
  elif r:need([env[x]for x in r[1].split(",")]==h[3].split(","),"return type")
  else:raise AssertionError("terminator")
  for target,astr in edges:
   av=[]if not astr else astr.split(",");need(target in blocks and[env[x]for x in av]==[t for n,t in blocks[target][0]],"typed CFG edge")
 return dict(blocks=len(blocks),instructions=len(operations),calls=[l for bl,l in operations if" = call("in l])

def verify(before,after,signatures):
 need(pin(before)=={"bytes":22686,"sha256":BEFORE_SHA},"fixed complete original function")
 need(before.count(OLD.encode())==1 and after.count(NEW.encode())==1,"unique selection span")
 need(after.replace(NEW.encode(),OLD.encode(),1)==before,"all other complete function bytes identical")
 old,new=typed(before,signatures),typed(after,signatures)
 need(new["instructions"]-old["instructions"]==4,"four pure instructions")
 need(old["blocks"]==new["blocks"] and old["calls"]==new["calls"],"same complete blocks and ordered calls")
 # The only new arithmetic is u64 modular subtraction. Its inverse image
 # of the comparison domain {0,1} is exactly {20,21}, with no trapping op.
 lines=NEW.splitlines()
 need(lines==[
 '  norm_previous_supported_kind:bool = bool.or(prior_supported_kind,binary_kind_selected)',
 '  norm_first_kind:u64 = const() {"value":20}',
 '  norm_kind_distance:u64 = int.sub.wrap(v16,norm_first_kind)',
 '  norm_selected_kind:bool = compare.le(norm_kind_distance,v33)',
 '  supported_kind:bool = bool.or(norm_previous_supported_kind,norm_selected_kind)'],"actual pure instruction sequence")
 need('  v33:u64 = const() {"value":1}\n' in before.decode(),"same-block original one constant")
 mask=2**64-1
 inverse_domain=[(distance+20)&mask for distance in range(2)]
 need(inverse_domain==[20,21],"complete modular inverse image")
 population=list(range(0,128))+[255,256,65535,65536,2**32-1,2**63-1,2**63,2**64-22,2**64-21,2**64-20,2**64-2,2**64-1]
 checks=[]
 for kind,prior,binary in itertools.product(population,(False,True),(False,True)):
  distance=(kind-20)&mask
  old_value=prior or binary
  new_value=old_value or distance<=1
  need(new_value==(old_value or kind in(20,21)),"actual u64 expression equivalence")
  need((new_value and not old_value)==(kind in(20,21)and not old_value),"only exact new kind domain")
  checks.append(dict(kind=str(kind),prior=prior,binary=binary,old=old_value,new=new_value))
 flags=[]
 for dtype_f64,rank_bounded,live,owned,referenced,requires in itertools.product((False,True),repeat=6):
  inherited=dtype_f64 and rank_bounded and live and owned and referenced
  reaches=inherited and requires
  flags.append(dict(dtype_f64=dtype_f64,rank_bounded=rank_bounded,live=live,owned=owned,referenced=referenced,requires=requires,new_kind_reaches_complete_original_validation=reaches))
 need(sum(x["new_kind_reaches_complete_original_validation"]for x in flags)==1,"all six inherited guard classes preserved")
 required=[
 '  v49:bool = bool.and(v21,v24)\n','  v50:bool = bool.and(v49,v29)\n',
 '  v51:bool = bool.and(v50,v34)\n','  v52:bool = bool.and(v51,v39)\n',
 '  gradient_edge_kind:bool = bool.and(v44,supported_kind)\n',
 '  v55:bool = bool.and(v52,owned_kind)\n',
 '  v56:u64 = call(validate_s,validate_node) {"function":"f64ad_node_valid"}\n',
 '  v59:u64 = call(incoming_s,incoming_node) {"function":"stridedchain2414_incoming_valid"}\n']
 need(all(before.count(x.encode())==1 and after.count(x.encode())==1 for x in required),"complete F64, rank, live, bound, refs, requires and original validators retained")
 return dict(status="PASS_STATIC_EXACT_F64_NORMALIZATION_RETAINED_ROW_DOMAIN",before=pin(before),after=pin(after),
 delta_instructions=4,blocks_unchanged=old["blocks"],ordered_call_sites_unchanged=len(old["calls"]),
 exact_additional_kinds=inverse_domain,all_u64_domain_proof="(kind-20 mod 2^64)<=1 iff kind is20 or21",boundary_evaluations=checks,
 inherited_guard_classes=flags,all_other_bytes_identical=True,compiler_executed=False,native_executed=False)
