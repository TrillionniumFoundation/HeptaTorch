"""Source-only V4: original support-export ABI resolution for the frozen V3 capacity relocation."""
import argparse,ast,copy,hashlib,json,os,re,stat,sys,time,traceback,types,zlib
from pathlib import Path
RT="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source/"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
CAP="tools/current_runtime/half_view_capacity_source_r47_v1"
UNION="tools/current_runtime/half_view_composed_source_r47_v1"
SHARED=CAP+"/SHARED_TYPE_V4_CACHED_STATIC_AND_SOURCE.json"
DRAFT=CAP+"/VIEW32_DRAFT_WITH_WHOLE_FUNCTION_INVERSES.json"
CAST=UNION+"/CAST_HALF_COMPOSITION.json"
SCATTER=UNION+"/LOW_SCATTER_F64_HALF_UNION.json"
PROJECTION="tools/current_runtime/half_view_static_preparation_r47_v1/PURE_PREDICATE_PROJECTION.py"
CHECKPOINT="tools/current_runtime/retained_cast_lifetime_r47_v1/RECOVERY_CHECKPOINT.json"
CDE_INDEX="docs/recovery/r47-CDE822e-source-and-original3918-v1/STATIC_SOURCE_INDEX.json"
UNIFIED="tools/current_runtime/unified_public_interfaces_r47_v1/SOURCE_ENDPOINTS.json"
ORIGINAL_COMPOSER="tools/current_runtime/combined_cast_half_view_source_r47_v1/COMPOSE_RESTORED_SOURCE.py"
VIEW_PROJECTION_FIX="tools/current_runtime/combined_cast_half_view_projection_r47_v2/RANKN_VIEWS_PROJECTION.json"
PREVIOUS_COMPOSER="tools/current_runtime/combined_cast_half_view_projection_r47_v2/COMPOSE_RESTORED_SOURCE_V2.py"
CAPACITY_FIX="tools/current_runtime/combined_cast_half_view_capacity_r47_v3/THREE_FUNCTION_CAPACITY_PROJECTION.json"
PREVIOUS_CAPACITY_COMPOSER="tools/current_runtime/combined_cast_half_view_capacity_r47_v3/COMPOSE_RESTORED_SOURCE_V3.py"
SUPPORT_BINDING_FIX="tools/current_runtime/combined_cast_half_view_support_r47_v4/SUPPORT_ABI_CONTRACT.json"
FIXED={
 PREVIOUS_CAPACITY_COMPOSER:(39489,"3c09d6af3c24272e80160369152a8b57b15d7308f1c99e1b305ac6a3545d6127"),
 SUPPORT_BINDING_FIX:(57563,"3d9ad294cec01bedf56f80cc6d529fdfaf636c163f3e4d43e062b3930c74159a"),
 PREVIOUS_COMPOSER:(31485,"c1651b46a1ef1ddfaaf9c3a8324f835cdda4d13439b5d1100eaf687923dfcade"),
 CAPACITY_FIX:(70952,"cba056fd0b4ebbec5216677eccf88c8a603188cdcd600e047579b16b62f215bd"),
 ORIGINAL_COMPOSER:(28272,"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"),
 VIEW_PROJECTION_FIX:(123777,"bf0dba5a4b50499386306ba1ac19049bd7bde491b72c779fb59a7865e951b5cc"),
 SHARED:(230219,"37528a489a261faf0c0aeff87186f860332c7e46d4aa640fe1cf846c2f6bb37e"),
 DRAFT:(540301,"941024a0a8b44298abd15c4f893ef5db845c419986553b4b2e42b7daf6969b49"),
 CAST:(33443,"855f53a319adb6c5c9239822ca0e5cdcd80f15c1efc62c5a75d950b5d7c96e76"),
 SCATTER:(94841,"80c07b2efae9ddb92f891959b7a66c2a6c81fc3c1cc543b1a9eec86291249aea"),
 PROJECTION:(7615,"ddacbd138ce95520527597373a6fd82589816aceb6617260cfc4337f6529935f"),
 CHECKPOINT:(278290,"c0a26a8bc5e8e11f89e6e8015b8ef355fb14463ba85d2edf4a4867aee767caa4"),
 CDE_INDEX:(39368,"d047e02bc6ac52d20f2fb6a17aea3f2e6a9d5b6be7e98bedca4f1e68ac6886cc"),
 UNIFIED:(13728,"65ac31ce299acf2d6fc5e6896b1229c80f06692d183a4cb6a694bd747abcfb9b")}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
 "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,
 "results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
QUERY="native_f32_owned_graph_query_r46_v1"
LOCAL="normalization_cast_local_r46_v1"
LOW="rankn_cast_ad_low_scatter_valid_r46_v1"
def need(v,msg):
 if not v:raise ValueError(msg)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate JSON key "+k);out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def no_links(p):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute non-symlink path "+str(p))
def relative(n):
 p=Path(n);need(n==p.as_posix()and not p.is_absolute()and".."not in p.parts,"normalized member "+n);return p
def read_file(p,expected=None):
 no_links(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
 if expected is not None:need(pin(b)==ident(expected),"complete input identity "+str(p))
 return b
def write(p,b):
 no_links(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read_file(p)==b,"whole output readback");return dict(path=str(p),**pin(b))
def members(root):
 no_links(root);need(root.is_dir(),"assembly directory")
 result=set()
 for p in root.rglob("*"):
  no_links(p);m=p.lstat().st_mode;need(stat.S_ISREG(m)or stat.S_ISDIR(m),"ordinary assembly member")
  if stat.S_ISREG(m):result.add(p.relative_to(root).as_posix())
 return result
def assembly(root,I):
 out={}
 for group,directory,count in GROUPS:
  need(len(I[group])==count and members(root/directory)==set(I[group]),"complete assembly membership "+group)
  out[group]={n:read_file(root/directory/relative(n),row)for n,row in I[group].items()}
  if group!="source82":
   for b in out[group].values():ast.parse(b)
 return out
def load(name,body,path):
 ast.parse(body);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(body,str(path),"exec"),m.__dict__);return m
def once(raw,b,a,label):
 need(raw.count(b)==1,"unique preimage "+label);out=raw.replace(b,a,1)
 need(out.count(a)==1 and out.replace(a,b,1)==raw,"whole inverse "+label);return out
def edits(raw,rows,label):
 out=raw
 for i,e in enumerate(rows):out=once(out,e["before"].encode(),e["after"].encode(),label+":"+str(i))
 back=out
 for e in reversed(rows):back=once(back,e["after"].encode(),e["before"].encode(),label+":inverse")
 need(back==raw,"complete edits inverse "+label);return out
def record(b,a,**extra):return dict(before=pin(b),after=pin(a),whole_before_utf8=b.decode(),whole_after_utf8=a.decode(),**extra)
def blocks(raw):
 t=raw.decode();hs=list(re.finditer(r"(?m)^block ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\)\n",t))
 need(hs and t.endswith("end\n"),"whole block envelope");end=t.rfind("\nend\n")+1
 rows=[(m[1],t[m.start():hs[i+1].start()if i+1<len(hs)else end])for i,m in enumerate(hs)]
 need(len(dict(rows))==len(rows),"unique blocks")
 return t[:hs[0].start()],rows,t[end:]
def query_merge(common,current,half,expected):
 h,bs,t=blocks(common);ch,cs,ct=blocks(current);hh,hs,ht=blocks(half)
 need((h,t)==(ch,ct)==(hh,ht),"query ABI and envelope")
 b,c,d=dict(bs),dict(cs),dict(hs)
 need(set(d)==set(b)and set(b)<=set(c),"query block membership")
 joined=[];changed=[]
 for n,v in cs:
  if n not in b or d[n]==b[n]:joined.append(v);continue
  need(v==b[n],"overlapping query block "+n);joined.append(d[n]);changed.append(n)
 result=(h+"".join(joined)+t).encode()
 need(result==expected,"query whole block result")
 back=result
 for n in changed:back=once(back,d[n].encode(),b[n].encode(),"query whole block inverse")
 need(back==current,"query current inverse")
 # Applying current-only block changes after half produces the same complete body.
 other=(h+"".join(d[n]if n in b and c[n]==b[n]else c[n]for n,_ in cs)+t).encode()
 need(other==result,"query opposite forward order")
 return dict(common=record(common,half),current=record(current,result),
  half_changed_blocks=changed,current_changed_blocks=[n for n,v in cs if n not in b or v!=b[n]],
  both_forward_orders_equal=True,full_inverse=True)
def recover_query(S):
 q=S["cached_full_original_half18_bodies"][QUERY];after=q["whole_utf8"].encode()
 need(pin(after)==ident(q),"complete half query")
 result=after;rows=[]
 for sp in S["exact_region_specs"]:
  if sp["fn"]!=QUERY:continue
  lines=result.decode().splitlines(keepends=True)
  aa=[i for i,x in enumerate(lines)if x.startswith("  "+sp["first"]+":")]
  zz=[i for i,x in enumerate(lines)if x.startswith("  "+sp["last"]+":")]
  need(len(aa)==len(zz)==1 and aa[0]<zz[0],"exact half type region")
  a,b=aa[0],zz[0]+1
  old="".join(lines[a:a+4]).replace(sp["last"]+"_original:bool",sp["last"]+":bool")
  new="".join(lines[a:b]);rows.append(dict(block=sp["block"],before=old,after=new))
  result=once(result,new.encode(),old.encode(),"recover shared query")
 expected=S["cached_intersection_report"]["functions"][QUERY]["original"]
 need(pin(result)==ident(expected),"exact recovered93501 query identity")
 need(edits(result,rows,"query recovered forward")==after,"exact half query restoration")
 return result,after,rows
def source_maps(M,src):
 defs=M.parse_source(src[RT]);owners={};units={}
 for p,b in src.items():
  if "/units/"not in p or Path(p).stem in M.SUPPORT:continue
  u=M.parse_source(b,unit=True);units[p]=u
  for n,body in u["definitions"].items():
   need(n not in owners and defs["definitions"][n]==body,"exact unique owner "+n);owners[n]=p
 need(len(units)==62 and set(owners)==set(defs["definitions"]),"complete62 core owners")
 return defs,owners,units
def manifest(M,src,name):
 out=dict(src);m=parse(src[MR]);d=M.parse_source(out[RT]);m["name"]=name
 m["runtime"].update(sha256=pin(out[RT])["sha256"],**{k:d[k]for k in("functions","blocks","instructions")})
 m.pop("expected_native_sha256",None)
 for r in m["units"]:
  digest=pin(out[PREFIX+r["path"]])["sha256"]
  if digest!=r["sha256"]:r.pop("expected_object_sha256",None)
  r["sha256"]=digest
 out[MR]=enc(m);return out
def check(M,src,root):
 m=parse(src[MR])
 def bind(p,digest):
  b=src[PREFIX+p.relative_to(root).as_posix()]
  need(pin(b)["sha256"]==digest,"original static input hash");return b
 raw,units,summary=M.check_sources(m,root,bind)
 need(raw==src[RT]and len(units)==64 and M.LIMITS==LIMITS,"original64/14 gate")
 ext=sum(sum(n.decode()not in u["definitions"]for n in M.CALL.findall(body))for _,_,u in units for body in u["definitions"].values())
 return dict(**summary,external_calls=ext,limits=M.LIMITS)
def replace_body(src,owners,name,old,new,label):
 out=dict(src)
 for p in(RT,owners[name]):out[p]=once(out[p],old,new,label+":"+name)
 need(old.split(b"\n",1)[0]==new.split(b"\n",1)[0],"full ABI preserved "+name)
 return out
def repairs(M,src,owners,C,label,proofs):
 out=dict(src)
 for prefix,name,helper in(("castDefaultKind43","header","rankn_previous_private_tensor"),
                          ("castDefaultKind43RetiredParent","retired","cast_retired_view_metadata_r48_v1")):
  sp=copy.deepcopy(C["castDefaultKind43GradientSpecV1"if name=="header"else prefix+"SpecV1"])
  D=M.parse_source(out[RT])["definitions"];old=D[sp["function"]]
  new=edits(old,sp["edits"],"repair "+name)
  if name=="header":need(pin(old)==sp["before"]and pin(new)==sp["after"],"original complete header")
  sp.update(before=pin(old),after=pin(new),whole_before=old.decode(),whole_after=new.decode())
  before=out;out=replace_body(out,owners,sp["function"],old,new,name)
  sp["import_change"]=dict(added=False,declaration="",anchor="")
  if name=="header":
   u=M.parse_source(before[sp["owner"]],unit=True)
   decl=re.sub(rb"entry\([^)]*\)$",b"external()",D[helper].split(b"\n",1)[0])+b"\n"
   first=M.HEADER.search(out[sp["owner"]]);need(first is not None,"original import anchor")
   if helper not in u["signatures"]:
    anchor=out[sp["owner"]][first.start():first.end()]
    out[sp["owner"]]=once(out[sp["owner"]],anchor,decl+anchor,"header import")
    sp["import_change"]=dict(added=True,declaration=decl.decode(),anchor=anchor.decode())
   else:need(u["imports"][helper]==M.parse_source(before[RT])["signatures"][helper],"existing exact import")
  out=manifest(M,out,"combined_cast_half_"+label+"_"+name)
  sp["manifest_before"]=before[MR].decode();sp["manifest_after"]=out[MR].decode()
  T=load("_joint_"+label+name+"_T",C[prefix+"TransformV1"].encode(),prefix+"Transform.py")
  V=load("_joint_"+label+name+"_V",C[prefix+"VerifierV1"].encode(),prefix+"Verifier.py")
  need(T.forward(before,sp)==out and T.inverse(out,sp)==before,"original whole82 T inverse")
  result=V.verify(before,out,sp,M,D[helper]);proofs.append(dict(name=label+"_"+name,spec=sp,proof=result))
 return out
def half18(M,src,half,owners,S,C,proofs,label):
 ds=M.parse_source(src[RT])["definitions"];dh=M.parse_source(half[RT])["definitions"]
 rows=S["cached_intersection_report"]["functions"]
 need(len(rows)==18,"complete eighteen-function intersection")
 common,halfquery,qe=recover_query(S);out=dict(src)
 for name,row in rows.items():
  need(pin(dh[name])==ident(row["half"]),"complete half18 body "+name)
  old=ds[name]
  if name==QUERY:
   need(pin(old)==ident(row["current"])and dh[name]==halfquery,"exact two query parents")
   new=edits(old,qe,"half query projection")
   need(pin(new)==ident(S["parent_capacity_report"]["query"]),"historical114859 composed query identity")
   qp=query_merge(common,old,halfquery,new)
   proofs.append(dict(name=label+"_query_common_ancestor",proof=qp,edits=qe))
  elif name==LOCAL and pin(old)==ident(C["actual_body_checks"]["retired"]["published_after"]):
   lc=C["actual_body_checks"]["retired"]
   new=edits(old,lc["half18_edits"],"half local after retired")
   need(new.decode()==lc["whole_composed_after_utf8"]and pin(new)==ident(lc["composed_after"]),"exact16915 union")
  else:
   need(row["state"]=="same_original"and pin(old)==ident(row["current"])==ident(row["original"]),"same whole common parent "+name)
   new=dh[name]
  out=replace_body(out,owners,name,old,new,label)
  proofs.append(dict(name=label+"_"+name,function=record(old,new),half_input=ident(row["half"])))
 # The full unchanged members remain explicit; no owner-wide replacement occurs.
 need(set(M.parse_source(out[RT])["definitions"])==set(ds),"eighteen changes add no function")
 return manifest(M,out,"combined_cast_half_"+label)
def raw_axes_half_projection(old,row,R):
 need(R["schema"]=="r47.rankn-view-half-projection.raw-axis-preserving.v2"and R["function"]=="rankn_views_tensor","fixed raw-axis projection")
 need(old==R["whole_before_utf8"].encode()and pin(old)==R["before"],"exact complete current view preimage")
 promotion=R["raw_axes_promotion"]
 need(promotion["whole_common_utf8"]==row["before_utf8"]and promotion["whole_frozen_half_utf8"]==row["after_utf8"],"complete original half view pair")
 need(pin(promotion["whole_common_utf8"].encode())==promotion["common"]and pin(promotion["whole_frozen_half_utf8"].encode())==promotion["frozen_half"],"full donor identities")
 need(R["original_frozen_edits"]==row["exact_edits"],"all original frozen view edits retained")
 new=edits(old,R["effective_edits"],"saved-axis-preserving half view")
 need(new==R["whole_after_utf8"].encode()and pin(new)==R["after"],"complete corrected view result")
 donor=edits(promotion["whole_frozen_half_utf8"].encode(),promotion["block_edits"]+[promotion["append"]],"opposite saved-axis promotion")
 need(donor==new,"complete two-order view composition")
 h,old_blocks,t=blocks(old);nh,new_blocks,nt=blocks(new)
 before,after=dict(old_blocks),dict(new_blocks)
 need(h==nh and t==nt and set(after)==set(before)|{"half_edge"},"unchanged function ABI and one added block")
 need([n for n,_ in new_blocks if n!="half_edge"]==[n for n,_ in old_blocks],"original complete block order")
 unchanged=[n for n,b in old_blocks if after[n]==b]
 need(unchanged==promotion["unchanged_current_blocks"]and len(unchanged)==len(old_blocks)-1,"all other current blocks byte-equal")
 need("cast_original_edge"not in unchanged,"only the complete original edge block changes")
 for name in promotion["original_saved_blocks"]:
  need(name in before and before[name]==after[name],"full saved-parameter allocation/hold block retained")
 return new
def view32(M,src,owners,V,L,P,S,proofs,R):
 changes=V["product_changes"]["functions"];need(len(changes)==11,"eleven frozen view functions")
 D=M.parse_source(src[RT])["definitions"];semantic={}
 need(set(R["eleven"])==set(changes),"complete eleven current view contracts")
 for name,row in changes.items():
  b=row["before_utf8"].encode();a=row["after_utf8"].encode()
  need(pin(b)==ident(row["before"])and pin(a)==ident(row["after"]),"complete frozen view body "+name)
  need(edits(b,row["exact_edits"],"frozen "+name)==a,"original eleven forward inverse")
  old=D[name];effective=row["exact_edits"]
  need(pin(old)==R["eleven"][name]["before"],"complete current view body "+name)
  if name==LOW:
   for r in L["bodies"].values():need(pin(r["whole_utf8"].encode())==ident(r),"complete scatter evidence")
   need(old==L["bodies"]["published_f64"]["whole_utf8"].encode(),"preserved F64 predecessor")
   f=L["fragments"];new=once(old,f["published_f64"].encode(),f["composed"].encode(),"F64 plus half root predicate")
   effective=[dict(before=f["published_f64"],after=f["composed"])]
   common=L["bodies"]["common"]["whole_utf8"].encode()
   need(once(common,f["original"].encode(),f["composed"].encode(),"scatter common union")==new,"both scatter forward orders")
   need(new==L["bodies"]["composed"]["whole_utf8"].encode()and pin(new)["bytes"]==7450,"exact7450 safe union")
  elif name==R["function"]:
   new=raw_axes_half_projection(old,row,R);effective=R["effective_edits"]
  else:new=edits(old,row["exact_edits"],"view projection "+name)
  need(pin(new)==R["eleven"][name]["after"]and edits(old,effective,"actual complete view inverse "+name)==new,"whole current view result "+name)
  semantic[name]=new
  proofs.append(dict(name="view32_"+name,function=record(old,new),original_full_function_before=row["before"],original_full_function_after=row["after"],original_frozen_exact_edits=row["exact_edits"],exact_edits=effective))
 proofs.append(dict(name="saved_axis_half_projection_v2",specification=R,both_complete_orders_equal=True,all_eleven_current_preimages_checked=True))
 shared={x["fn"]for x in S["exact_region_specs"]}
 need(shared<set(semantic)and len(shared)==3,"three exact shared consumers")
 pure=V["product_changes"]["shared_type_helper_draft"];named=V["product_changes"]["new_source_helper"]
 for x in(pure,named):need(pin(x["whole_utf8"].encode())==ident(x),"complete helper")
 projected,partition=P.project({n:semantic[n].decode()for n in sorted(shared)},pure["whole_utf8"],S["exact_region_specs"])
 final=dict(semantic);final.update({n:b.encode()for n,b in projected.items()})
 out=dict(src)
 for n,b in final.items():out=replace_body(out,owners,n,D[n],b,"projected view")
 helpers={named["name"]:(owners[LOCAL],named["whole_utf8"].encode()),pure["name"]:(owners[QUERY],pure["whole_utf8"].encode())}
 need(not(set(helpers)&set(D)),"two helper names absent in parent")
 proofs.append(dict(name="complete_pure_projection_and_CSE",proof=partition))
 return out,helpers
def seal(M,src,owners,base_units,helpers,proofs):
 out=dict(src);added_exports={};added_imports={}
 for owner in sorted({p for p,_ in helpers.values()}):
  a=out[owner].index(b"exports(");z=out[owner].index(b")\n",a)+2;old=out[owner][a:z]
  names=sorted(n for n,(p,_)in helpers.items()if p==owner)
  new=old[:-2]+b","+b",".join(n.encode()for n in names)+b")\n"
  out[owner]=once(out[owner],old,new,"helper exports")
  added_exports[owner]=dict(before=old.decode(),after=new.decode())
 for name in sorted(helpers):
  owner,body=helpers[name];need(body.startswith(("fn "+name+"(").encode())and body.endswith(b"end\n"),"whole helper")
  out[RT]+=body;out[owner]+=body
 aggregate=M.parse_source(out[RT]);D=aggregate["definitions"]
 for owner,u in base_units.items():
  if out[owner]==src[owner]and not any(p==owner for p,_ in helpers.values()):
   # A semantic source edit may already be present in src; calls are still checked.
   pass
  names={m[1].decode()for m in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",out[owner])}
  calls={x.decode()for x in M.CALL.findall(out[owner])};missing=calls-names
  decls=[]
  for name in sorted(missing):
   need(name in D,"new external callee exists "+name)
   head=D[name].split(b"\n",1)[0];decl=re.sub(rb" entry\([^\n]+\)$",b" external()",head)+b"\n"
   need(decl!=head+b"\n","exact external ABI "+name);decls.append(decl)
  if decls:
   m=M.HEADER.search(out[owner]);need(m is not None,"original import insertion")
   out[owner]=out[owner][:m.start()]+b"".join(decls)+out[owner][m.start():]
  added_imports[owner]=[x.decode()for x in decls]
 # Full functions and modules are checked by the original builder below.
 out=manifest(M,out,"combined_cde822e_half18_retained_cast_view32_r47_v1")
 proofs.append(dict(name="helper_exports_and_exact_imports",exports=added_exports,imports=added_imports,
  helpers={n:dict(owner=p,whole_utf8=b.decode(),**pin(b))for n,(p,b)in helpers.items()}))
 return out
def relocate_capacity(M,src,owners,helpers,K,SK,proofs):
 need(K["schema"]=="r47.exact-three-whole-function-capacity-projection.v1","capacity spec schema")
 need(K["fixed_original_limits"]==LIMITS==M.LIMITS,"capacity original14 limits")
 recorded=K["recorded_v2_metrics"];metric_raw=recorded["whole_utf8"].encode()
 need(pin(metric_raw)==ident(recorded),"whole actual V2 metric record")
 metrics=unit_metrics(src)
 for v in metrics.values():
  v["violations"]=[k for k,n in(("source_bytes",v["bytes"]),("functions",v["signatures"]),("blocks",v["blocks"]),("instructions",v["instructions"]))if n>LIMITS[k]]
 need(metrics==parse(metric_raw),"all64 exact source-v2 pre-gate metrics")
 D=M.parse_source(src[RT]);old_owners=dict(owners)
 for name,(owner,body)in helpers.items():
  need(name not in old_owners and D["definitions"][name]==body,"exact helper owner")
  old_owners[name]=owner
 need(set(old_owners)==set(D["definitions"]),"complete pre-relocation owners")
 original=dict(src);out=dict(src);rows=K["functions"];names=[r["name"]for r in rows]
 need(len(rows)==3 and len(set(names))==3,"exact three whole functions")
 need(set(K["units"])=={r[k]for r in rows for k in("from","to")},"exact four units")
 expected_owners=dict(old_owners)
 for r in rows:
  n=r["name"];body=r["function"]["whole_utf8"].encode()
  need(pin(body)==ident(r["function"])and D["definitions"][n]==body,"complete current function "+n)
  need(old_owners[n]==r["from"]and src[r["from"]].count(body)==1,"current aggregate/owner "+n)
  head=body.split(b"\n",1)[0];decl=re.sub(rb" entry\([^\n]+\)$",b" external()",head)+b"\n"
  need(decl==r["external_declaration"].encode()and src[r["to"]].count(decl)==1,"existing target complete ABI "+n)
  callers=sorted(f for f,b in D["definitions"].items()if n.encode()in M.CALL.findall(b))
  need(callers==r["callers"]and all(old_owners[f]==r["to"]for f in callers),"all callers already in target "+n)
  need(r["from"]!=r["to"],"real relocation")
  expected_owners[n]=r["to"]
 for owner,r in K["units"].items():
  raw=out[owner];need(pin(raw)==ident(r["before"]),"whole V2 unit preimage "+owner)
  for e in r["steps"]:
   at=e["at"];before=e["before_utf8"].encode();after=e["after_utf8"].encode()
   need(type(at)is int and 0<=at<=len(raw)and pin(raw)==ident(e["whole_before"]),"exact step state "+e["label"])
   need(raw[at:at+len(before)]==before,"exact step bytes "+e["label"])
   if before:need(raw.count(before)==1,"unique capacity preimage "+e["label"])
   else:need(at==len(raw),"only end append has empty preimage")
   new=raw[:at]+after+raw[at+len(before):]
   need(new[:at]+before+new[at+len(after):]==raw and pin(new)==ident(e["whole_after"]),"step full inverse "+e["label"])
   raw=new
  need(pin(raw)==ident(r["after"]),"complete relocated unit "+owner);out[owner]=raw
  back=raw
  for e in reversed(r["steps"]):
   at=e["at"];before=e["before_utf8"].encode();after=e["after_utf8"].encode()
   need(pin(back)==ident(e["whole_after"])and back[at:at+len(after)]==after,"reverse exact step")
   back=back[:at]+before+back[at+len(after):]
   need(pin(back)==ident(e["whole_before"]),"reverse whole step")
  need(back==original[owner],"complete original unit recovered")
 ND,NO,NU=source_maps(M,out)
 need(out[RT]==original[RT]and ND["definitions"]==D["definitions"]and ND["signatures"]==D["signatures"],"entire runtime/all bodies/all ABI unchanged")
 need(NO==expected_owners,"only three exact ownership changes")
 support_units={}
 need(set(SK["support_sources"])==set(M.SUPPORT),"exact original support inventory")
 for name,digest in M.SUPPORT.items():
  r=SK["support_sources"][name];p=PREFIX+"units/"+name+".hepta"
  need(p==r["member"]and p in original and original[p]==out[p],"unchanged complete support source "+name)
  need(pin(original[p])==ident(r)and r["sha256"]==digest and original[p]==r["whole_utf8"].encode(),"fixed support source identity "+name)
  su=M.parse_source(original[p],unit=True)
  abi=lambda sig:[[v.decode("ascii")for v in group]for group in sig]
  need(su["exports"]==r["exports"]and {n:abi(su["signatures"][n])for n in su["exports"]}==r["exported_ABIs"],"complete exported support ABI "+name)
  need({n:abi(v)for n,v in su["imports"].items()}==r["imported_ABIs"],"complete imported support ABI "+name)
  support_units[p]=su
 # The two frozen overcapacity preimages are inventoried, never accepted as passing units.
 # New output units above were parsed by the unchanged original capacity-enforcing parser.
 def frozen_core_unit(owner):
  raw=original[owner];head=re.match(rb"hia-asm.v1 hepta.hia.program.v8 "+M.NAME+rb"\n",raw)
  need(head is not None,"complete frozen unit header "+owner);cursor=head.end()
  need(raw[cursor:].startswith(b"exports("),"frozen core export header "+owner)
  end=raw.find(b")\n",cursor);need(end>=0,"complete frozen exports "+owner)
  exports=raw[cursor+8:end].decode("ascii").split(",");cursor=end+2
  need(len(set(exports))==len(exports)and all(re.fullmatch(M.NAME,n.encode())for n in exports),"exact frozen export names "+owner)
  definitions={};imports={};signatures={};calls={}
  while cursor<len(raw):
   h=M.HEADER.match(raw,cursor);need(h is not None,"unparsed frozen unit bytes "+owner)
   name=h[1].decode("ascii");need(name not in signatures,"duplicate frozen declaration "+name)
   signatures[name]=M.signature(h)
   if h[5]==b"external()":
    imports[name]=signatures[name];cursor=h.end()
   else:
    body=D["definitions"].get(name)
    need(body is not None and old_owners[name]==owner and raw[cursor:cursor+len(body)]==body,"whole frozen core body "+name)
    need(signatures[name]==D["signatures"][name],"frozen core ABI "+name)
    definitions[name]=body;calls[name]={v.decode("ascii")for v in M.CALL.findall(body)};cursor+=len(body)
  need(set(exports)==set(definitions)=={n for n,p in old_owners.items()if p==owner},"complete frozen core ownership "+owner)
  need(all(targets<=signatures.keys()for targets in calls.values()),"every frozen call has a complete declaration "+owner)
  return dict(definitions=definitions,imports=imports,signatures=signatures,exports=exports,calls=calls)
 before_units=dict(NU)
 for owner in NU:
  if owner in K["units"]:before_units[owner]=frozen_core_unit(owner)
  else:need(original[owner]==out[owner],"nonrelocated whole unit unchanged "+owner)
 before_units.update(support_units);after_units=dict(NU);after_units.update(support_units)
 def dependency_sets(all_units):
  need(len(all_units)==LIMITS["objects"]==64,"complete core plus support graph")
  providers={}
  for owner,unit in all_units.items():
   for name in unit["exports"]:
    need(name in unit["definitions"]and name not in providers,"unique actual global export "+name)
    providers[name]=(owner,unit["signatures"][name])
  dependencies={}
  for owner,unit in all_units.items():
   deps=set()
   for name,sig in unit["imports"].items():
    need(name in providers,"actual exported callee "+name)
    target,actual=providers[name]
    need(target!=owner and sig==actual,"full external signature/effect match "+name)
    deps.add(target)
   for name,body in unit["definitions"].items():
    for callee in M.CALL.findall(body):
     target=callee.decode("ascii")
     # Support-private functions are local; only imports resolve through global exports.
     need(target in unit["definitions"]or target in unit["imports"],"complete local/import call "+name+" -> "+target)
   dependencies[owner]=deps
  resolved=set()
  while len(resolved)<len(all_units):
   ready={p for p,deps in dependencies.items()if p not in resolved and deps<=resolved}
   need(ready,"cyclic complete64 module graph");resolved|=ready
  return dependencies,providers
 before_edges,before_providers=dependency_sets(before_units)
 after_edges,after_providers=dependency_sets(after_units)
 need(before_edges==after_edges,"all64 core and support module edges unchanged")
 need(set(before_providers)==set(after_providers),"unchanged complete global export set")
 for name,(owner,sig)in before_providers.items():
  expected=expected_owners.get(name,owner)
  need(after_providers[name]==(expected,sig),"exact provider owner/full ABI "+name)
 def support_callees(mapping,providers):
  result={p:set()for p in set(mapping.values())}
  for name,body in D["definitions"].items():
   for raw_name in M.CALL.findall(body):
    target=raw_name.decode()
    if target not in mapping:
     need(target in providers and providers[target][0]in support_units,"callee is an actual support export "+target)
     result[mapping[name]].add(target)
  return result
 before_noncore=support_callees(old_owners,before_providers)
 after_noncore=support_callees(NO,after_providers)
 need(before_noncore==after_noncore,"core-to-support exported call sets unchanged")
 external_before=sum(old_owners[f]!=old_owners.get(n.decode())for f,b in D["definitions"].items()for n in M.CALL.findall(b))
 external_after=sum(NO[f]!=NO.get(n.decode())for f,b in D["definitions"].items()for n in M.CALL.findall(b))
 need(external_after-external_before==K["expected_external_call_delta"]["total"],"exact external call delta")
 for owner,r in K["units"].items():
  unit=NU[owner];need(len(unit["definitions"])==r["metrics_after"]["definitions"],"definition inventory after move")
  old_imports={m[1].decode():m[0]for m in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* external\(\)\n",original[owner])}
  removed={v["name"]for v in rows if v["to"]==owner}
  need(set(unit["imports"])==(set(old_imports)-removed)|set(r["added_imports"]),"only exact import changes "+owner)
  for n in unit["imports"]:need(n in after_providers and unit["imports"][n]==after_providers[n][1],"full current import ABI "+n)
  need(set(unit["exports"])==set(unit["definitions"]),"exact export/definition set "+owner)
  measured=unit_metrics({owner:out[owner]})[owner]
  need(all(measured[k]==r["metrics_after"][k]for k in measured),"complete after unit metrics")
  for k,n in(("source_bytes",measured["bytes"]),("functions",measured["signatures"]),("blocks",measured["blocks"]),("instructions",measured["instructions"])):
   need(n<=LIMITS[k],"unchanged unit capacity "+owner+" "+k)
  local_before={m[1].decode()for m in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\(",original[owner])}
  eb=sum(n.decode()not in local_before for n in M.CALL.findall(original[owner]))
  ea=sum(n.decode()not in unit["definitions"]for n in M.CALL.findall(out[owner]))
  need(dict(before=eb,after=ea,delta=ea-eb)==K["expected_external_call_delta"]["per_unit"][owner],"unit external call count")
 out=manifest(M,out,"combined_cde822e_half18_retained_cast_view32_capacity_r47_v3")
 need(sorted(p for p in original if original[p]!=out[p])==K["expected_changed_source_members"],"exact four units plus manifest")
 restored=dict(out)
 for p in K["units"]:restored[p]=original[p]
 restored[MR]=original[MR];need(restored==original,"all82 exact relocation inverse")
 def lists(rows):return {k:sorted(v)for k,v in sorted(rows.items())}
 fact=dict(functions=names,changed_unit_paths=sorted(K["units"]),runtime_unchanged=True,all_existing_functions_and_ABIs_unchanged=True,
  exact_owner_changes={r["name"]:dict(before=r["from"],after=r["to"])for r in rows},
  complete_unit_inverses=True,all82_inverse=True,all_core_and_support_edges_unchanged=True,
  external_calls_delta=external_after-external_before,
  unit_metrics_before={p:r["metrics_before"]for p,r in K["units"].items()},
  unit_metrics_after={p:r["metrics_after"]for p,r in K["units"].items()},
  support_binding_v4=dict(original_builder=SK["original_builder"],support_sources={p:pin(original[p])for p in support_units},
   complete64_import_ABIs_checked=True,local_support_private_names_resolved_locally=True,global_export_count=len(after_providers),
   before_overcapacity_units_inventoried_only=True,after_original_unit_parser_used=True),
  original14_limits=LIMITS,compiler_executed=False,native_executed=False)
 proofs.append(dict(name="three_exact_whole_function_capacity_relocation",fact=fact,specification=K,
  whole_units={p:record(original[p],out[p])for p in K["units"]},
  manifest=record(original[MR],out[MR]),core_owner_edges=lists({p:{v for v in deps if v not in support_units}for p,deps in before_edges.items()if p not in support_units}),
  noncore_declared_callees=lists(before_noncore),all64_module_dependencies=lists(before_edges),
  complete_support_units={p:dict(identity=pin(original[p]),exports=u["exports"],
   exported_ABIs={n:abi(u["signatures"][n])for n in u["exports"]})for p,u in support_units.items()}))
 return out,fact
def complete_inverse(before,after,label):
 need(set(before)==set(after)and len(before)==82,"whole82 inverse membership")
 differences={n:record(before[n],after[n])for n in before if before[n]!=after[n]}
 forward=dict(before)
 for n,r in differences.items():
  need(forward[n]==r["whole_before_utf8"].encode(),"inverse before bytes")
  forward[n]=r["whole_after_utf8"].encode()
 need(forward==after,"whole82 forward")
 back=dict(after)
 for n,r in reversed(list(differences.items())):
  need(back[n]==r["whole_after_utf8"].encode(),"inverse after bytes")
  back[n]=r["whole_before_utf8"].encode()
 need(back==before,"whole82 reverse")
 return dict(parent=label,before82={n:pin(b)for n,b in before.items()},after82={n:pin(b)for n,b in after.items()},
  changed=differences,all82_forward_inverse=True)
def unit_metrics(src):
 return {n:dict(bytes=len(b),signatures=len(re.findall(rb"(?m)^fn ",b)),blocks=len(re.findall(rb"(?m)^block ",b)),instructions=b.count(b" = "))
  for n,b in src.items()if"/units/"in n}
def unchanged_parents(root,I,expected):
 current=assembly(root,I);need(current==expected,"all parent bytes unchanged")
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--repository",required=True,type=Path)
 ap.add_argument("--cde-assembly",required=True,type=Path,help="exact recovered822e candidate")
 ap.add_argument("--half18-assembly",required=True,type=Path,help="exact half18 assembly before view32")
 ap.add_argument("--unified-clients",type=Path,help="optional exact unified28 root: client14/canonical_client14")
 ap.add_argument("--output",required=True,type=Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 ab=lambda p:Path(os.path.abspath(os.fspath(p)))
 repo,cde,halfroot,out=map(ab,(a.repository,a.cde_assembly,a.half18_assembly,a.output))
 for p in(repo,cde,halfroot):no_links(p);need(p.is_dir(),"input directory")
 no_links(out);need(not out.exists(),"fresh output")
 for p in(repo,cde,halfroot):
  need(p!=out and p not in out.parents and out not in p.parents,"output separate from inputs")
 loaded={n:read_file(repo/relative(n),dict(bytes=v[0],sha256=v[1]))for n,v in FIXED.items()}
 S,V,C,L=(parse(loaded[n])for n in(SHARED,DRAFT,CAST,SCATTER));R=parse(loaded[VIEW_PROJECTION_FIX]);K=parse(loaded[CAPACITY_FIX])
 need(pin(loaded[PREVIOUS_COMPOSER])==ident(K["parent_entry"]),"frozen complete V2 entry")
 SK=parse(loaded[SUPPORT_BINDING_FIX])
 need(SK["schema"]=="r47.complete-original-support-export-abi-binding.v1","support binding schema")
 need(pin(loaded[PREVIOUS_CAPACITY_COMPOSER])==ident(SK["parent_entry"]),"frozen complete V3 entry")
 need(pin(loaded[CAPACITY_FIX])==ident(SK["capacity_spec"])and ident(SK["original_builder"])==BUILDER,"exact original support contract")
 CP=parse(loaded[CHECKPOINT])["copies"];I=parse(loaded[CDE_INDEX])
 H=parse(V["base_source_index"]["whole_utf8"].encode());UE=parse(loaded[UNIFIED])
 need(pin(V["base_source_index"]["whole_utf8"].encode())==ident(V["base_source_index"]),"exact half18 index")
 need(I["limits"]==H["limits"]==LIMITS and I["unit_count"]==H["unit_count"]==64,"original64/14 limits")
 before=assembly(cde,I);donor=assembly(halfroot,H);selected={g:before[g]for g in("client14","canonical_client14")}
 selection="unchanged_CDE822e_clients"
 if a.unified_clients is not None:
  unified=ab(a.unified_clients);no_links(unified)
  need(out!=unified and unified not in out.parents and out not in unified.parents,"output separate from selected clients")
  for g in selected:
   need(members(unified/g)==set(UE["after"][g]),"complete unified client membership")
   selected[g]={n:read_file(unified/g/relative(n),row)for n,row in UE["after"][g].items()}
   for b in selected[g].values():ast.parse(b)
  selection="unchanged_published_unified28"
 need(pin(before["source82"][BP])==pin(donor["source82"][BP])==BUILDER,"same original18797 builder")
 M=load("_combined_exact_builder",before["source82"][BP],cde/"source82"/BP)
 need(M.LIMITS==LIMITS,"original unchanged limits")
 out.mkdir(parents=True);start=time.time_ns();proofs=[]
 self_path=ab(__file__);self_raw=read_file(self_path)
 controls={n:dict(path=str(repo/n),**pin(b))for n,b in loaded.items()}
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
   raise RuntimeError("source-only composer forbids compiler/native/network execution")
 sys.addaudithook(audit)
 try:
  checked_cde=check(M,before["source82"],out/"checks/cde")
  checked_half=check(M,donor["source82"],out/"checks/half18")
  D,owners,units=source_maps(M,before["source82"])
  HD=M.parse_source(donor["source82"][RT])
  need(set(HD["definitions"])<=set(D["definitions"]),"half18 introduces no unrecorded parent function")
  for k in("functions","blocks","instructions"):
   need(D[k]==I[k]and HD[k]==H[k],"recorded parent aggregate "+k)
  for key,field in(("controller","whole_utf8"),("request","whole_stdin_utf8"),("shared_helper","whole_utf8")):
   need(pin(S[key][field].encode())==ident(S[key]),"complete original shared control "+key)
  P=load("_exact_shared_type_projection",loaded[PROJECTION],repo/PROJECTION)
  original_ast=ast.parse(S["controller"]["whole_utf8"]);projection_ast=ast.parse(loaded[PROJECTION])
  functions=lambda tree:{n.name:ast.dump(n,include_attributes=False)for n in tree.body if isinstance(n,ast.FunctionDef)}
  oa,pa=functions(original_ast),functions(projection_ast)
  for name in("cse","parse_assignment","block_body","symbolic","eval_expr","boundaries"):
   need(oa[name]==pa[name],"unchanged original pure helper algorithm "+name)
  A=repairs(M,before["source82"],owners,CP,"repair_first",proofs)
  A=half18(M,A,donor["source82"],owners,S,C,proofs,"half_second")
  B=half18(M,before["source82"],donor["source82"],owners,S,C,proofs,"half_first")
  B=repairs(M,B,owners,CP,"repair_second",proofs)
  A=manifest(M,A,"combined_cast_half_common");B=manifest(M,B,"combined_cast_half_common")
  need(A==B,"both orders identical across all82 source members")
  local=C["actual_body_checks"]["retired"]
  need(M.parse_source(A[RT])["definitions"][LOCAL].decode()==local["whole_composed_after_utf8"],"retain exact16915 local")
  projected,helpers=view32(M,A,owners,V,L,P,S,proofs,R)
  final=seal(M,projected,owners,units,helpers,proofs)
  final,capacity_projection=relocate_capacity(M,final,owners,helpers,K,SK,proofs)
  FD=M.parse_source(final[RT])
  need(set(FD["definitions"])==set(D["definitions"])|set(helpers),"only two helper definitions added")
  need(all(FD["signatures"][n]==v for n,v in D["signatures"].items()),"every existing full ABI unchanged")
  allowed=set(S["cached_intersection_report"]["functions"])|set(V["product_changes"]["functions"])|{CP["castDefaultKind43GradientSpecV1"]["function"]}
  changed={n for n in D["definitions"]if D["definitions"][n]!=FD["definitions"][n]}
  need(changed==allowed,"complete changed-function census")
  need(pin(FD["definitions"][LOCAL])==ident(local["composed_after"]),"16915 local is preserved")
  need(pin(FD["definitions"][LOW])==ident(L["bodies"]["composed"]),"7450 low-scatter is preserved")
  hspec=CP["castDefaultKind43GradientSpecV1"]
  need(pin(FD["definitions"][hspec["function"]])==hspec["after"],"complete retained binding header preserved")
  both=dict(schema="r47.exact-cde822e-half18-source-composition.v1",
   cde=complete_inverse(before["source82"],final,"frozen_CDE822e"),
   half18=complete_inverse(donor["source82"],final,"frozen_half18"),
   proofs=proofs,repair_half_orders_all82_equal=True,capacity_projection_v3=capacity_projection,
   limits=LIMITS,selected_clients=selection,client_function_edits=[],
   historical_missing_records=S["unavailable_full_remote_documents"],
   original_shared_static_job_replayed=False,compiler_executed=False,native_executed=False)
  raw=enc(both);packed=zlib.compress(raw,9)
  dz=zlib.decompressobj();need(dz.decompress(packed)+dz.flush()==raw and dz.eof and not dz.unused_data,"whole inverse lossless")
  inv=write(out/"COMPLETE_TWO_PARENT_SOURCE82_INVERSE.json.zlib",packed)
  proof_pin=write(out/"INVERSE_IDENTITY.json",enc(dict(file=inv,decoded=pin(raw))))
  metrics=unit_metrics(final)
  for v in metrics.values():
   v["violations"]=[k for k,n in(("source_bytes",v["bytes"]),("functions",v["signatures"]),("blocks",v["blocks"]),("instructions",v["instructions"]))if n>LIMITS[k]]
  metric_pin=write(out/"PRE_GATE_UNIT_METRICS.json",enc(metrics))
  maps={}
  products={"source82":final,**selected}
  for group,directory,count in GROUPS:
   need(len(products[group])==count,"exact output membership")
   maps[group]={n:write(out/"candidate"/directory/relative(n),b)for n,b in products[group].items()}
  relocation=[]
  for label,root,index in(("CDE822e",cde,I),("half18",halfroot,H)):
   for group,directory,count in GROUPS:
    for name,e in index[group].items():
     relocation.append(dict(parent=label,group=group,member=name,original_path=e["path"],physical_path=str(root/directory/name),**ident(e)))
  ip=write(out/"INPUT_REBINDING.json",enc(dict(rows=relocation,repository_files=controls,controller=dict(path=str(self_path),**pin(self_raw)),
   selected_clients={g:{n:pin(b)for n,b in bs.items()}for g,bs in selected.items()},historical_host_paths_accessed=False)))
  # This original function rejects capacity/DAG/ABI failures; no limit is changed.
  checked=check(M,final,out/"candidate/source82"/PREFIX)
  unchanged_parents(cde,I,before);unchanged_parents(halfroot,H,donor)
  for n,b in loaded.items():need(read_file(repo/n)==b,"repository input unchanged")
  need(read_file(self_path)==self_raw,"controller unchanged")
  if a.unified_clients is not None:
   for g in selected:
    for n,b in selected[g].items():need(read_file(unified/g/n)==b,"unified client unchanged")
  counts={k:FD[k]for k in("functions","blocks","instructions")}
  counts.update(external_calls=checked["external_calls"],unit_count=64)
  index=dict(schema="r47.portable-combined-cast-half-view-source.v1",status="PASS_ORIGINAL_SOURCE_GATES_ONLY",
   **maps,**counts,limits=LIMITS,actual_cold=None,actual_native=None,actual_full_SOURCE=None)
  ix=write(out/"STATIC_SOURCE_INDEX.json",enc(index))
  report=dict(status="PASS_SOURCE_ONLY_EXACT_TWO_PARENT_COMPOSITION",source_index=ix,
   input_rebinding=ip,whole_inverse=dict(file=inv,decoded=pin(raw)),inverse_identity=proof_pin,pre_gate_metrics=metric_pin,
   original64_source_gate=checked,original_parent_gates=dict(CDE822e=checked_cde,half18=checked_half),
   full_existing_ABIs_preserved=True,changed_original_functions=sorted(changed),new_helpers=sorted(helpers),
   repair_half_orders_all82_equal=True,local_16915_preserved=True,scatter_7450_preserved=True,
   view_projection_v2=dict(function=R["function"],before=R["before"],after=R["after"],all_eleven_preimages_checked=True,original_helper=pin(loaded[ORIGINAL_COMPOSER])),
   capacity_projection_v3=capacity_projection,support_binding_v4=capacity_projection["support_binding_v4"],
   selected_clients=selection,client_function_edits=[],half_client_API_union_claimed=False,
   original14_limits=LIMITS,image_size_unmeasured=True,original_native_results_transferred=False,
   old_remote_inverse_bytes_recovered=False,old_ai395_jobs_replayed=False,
   compiler_executed=False,native_executed=False,full_SOURCE_admission=None,
   started_time_ns=start,finished_time_ns=time.time_ns())
  rp=write(out/"REPORT.json",enc(report));hp=write(out/"HANDOFF.json",enc(dict(report=rp,index=ix,inverse=inv,inputs=ip)))
  print(json.dumps(dict(status=report["status"],handoff=hp,source_index=ix,report=rp),sort_keys=True),flush=True)
  return 0
 except BaseException as error:
  write(out/"FAILURE.json",enc(dict(status="SOURCE_COMPOSITION_FAILED",error_type=type(error).__name__,
   error=str(error),traceback=traceback.format_exc(),original14_limits=LIMITS,
   preserved_output_directory=str(out),compiler_executed=False,native_executed=False,
   started_time_ns=start,finished_time_ns=time.time_ns())))
  raise
if __name__=="__main__":raise SystemExit(main())
