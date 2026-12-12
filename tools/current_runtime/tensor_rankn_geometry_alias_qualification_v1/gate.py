"""All2268 independent detached aliases, shared Version mutations and release orders."""
from pathlib import Path
import hashlib,importlib.util,itertools,struct,sys
P=Path(__file__).with_name("original_gate.py");raw=P.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"
sp=importlib.util.spec_from_file_location("rankn_original_complete_physical_gate_v3",P)
original=importlib.util.module_from_spec(sp);sys.modules[sp.name]=original
exec(compile(raw,str(P),"exec",dont_inherit=True,optimize=0),original.__dict__)
need=original.need;exact=original.exact
FILL_TWO={0:0x40000000,1:1,2:2,4:0x4000000000000000,5:0x4000,6:0x4000}
def counters():
 return dict(cases=0,success=0,reference_queries=0,reference_copies=0,aliases=0,version_mutations=0,release_events=0,snapshots=0,Owner_audits=0,stale_refusals=0,released_tensors=0)
def audit(state,native,count,label):
 original.audit(native);count["Owner_audits"]+=1
def observe(state,native,handle,expected,label,count):
 value=original.observe(state,native,handle,expected,label);count["snapshots"]+=1;return value
def alias(state,native,source,dtype,shape,strides,offset,elements):
 words=[dtype,len(shape),offset,elements,*shape,*strides];geo=struct.pack("<%dQ"%len(words),*words)
 return native.run([(147,1,6,source,state["ctx"]["wire"].Payload(geo),len(geo),0,0)])[0]["value"]
def group(state,native,handles,expected,label,count):
 need(set(handles)==set(expected["tensors"]),(label,"all remaining Tensor roles"))
 observed={n:observe(state,native,h,expected["tensors"][n],label+"/"+n,count)for n,h in handles.items()}
 pairs=[]
 for left,right in itertools.combinations(handles,2):
  a,b=observed[left],observed[right]
  pairs.append(dict(left=left,right=right,same_tensor=handles[left]==handles[right],
   same_storage=a["storage_handle"]==b["storage_handle"],same_version_value=a["snapshot"]["version"]==b["snapshot"]["version"]))
  need(a["version_handle"]==b["version_handle"] and handles[left]!=handles[right],"actual shared Version identity and distinct public Tensors")
  if a["geometry_hold"] and b["geometry_hold"]:need(a["geometry_hold"]!=b["geometry_hold"],"distinct owned geometry for detached aliases")
 value=dict(tensors={n:r["snapshot"]for n,r in observed.items()},relations=pairs)
 exact(value,expected,label)
 identities={n:{k:v for k,v in r.items()if k!="snapshot"}for n,r in observed.items()}
 return dict(reference=value,identities=identities)
def execute(state,native,row,count):
 ctx=state["ctx"];spec=row["spec"];i=spec["index"];baseline=ctx["life"].counts(native.owner(),ctx["Memory"])
 first_frame=native.frames+1;native.phase="case-%04d-create-source"%i
 handles={"source":original.create(ctx["wire"],native,spec)};audit(state,native,count,"source")
 roles=(("first","source",spec["alias_shape"],spec["alias_strides"],spec["alias_offset"]),
  ("second","first",spec["alias_shape"],spec["alias_strides"],spec["alias_offset"]),
  ("mutator","source",[spec["storage_elements"]],[1],0))
 for name,parent,shape,strides,offset in roles:
  native.phase="case-%04d-alias-%s"%(i,name)
  handles[name]=alias(state,native,handles[parent],spec["dtype"],shape,strides,offset,spec["storage_elements"])
  count["aliases"]+=1;audit(state,native,count,name)
 need(len(set(handles.values()))==4 and all(handles.values()),"four actual distinct Tensor handles")
 before=group(state,native,handles,row["before"],"before",count);observations=[]
 need([x["name"]for x in row["aliases"]]==["first","second","mutator"],"all fixed alias roles")
 for e in row["aliases"]:exact(row["before"]["tensors"][e["name"]],e["metadata"],"fixed alias metadata")
 for e in row["observations"]:
  name=e["tensor"];native.phase="case-%04d-query-%d-%s"%(i,e["repetition"],name);owner=native.owner()
  d=original.query(state,native,handles[name]);q=d["query"]
  value=dict(rank=q[2],sizes=d["shape"],strides=d["strides"],offset=q[4],numel=q[3],contiguous=original.contiguous(d["shape"],d["strides"]))
  exact(value,e["query"],"original alias query");after=observe(state,native,handles[name],e["after"],"after query",count)
  need(original.readonly_owner_equal(native.owner(),owner),"alias query/read preserves every physical Owner byte")
  need({k:v for k,v in after.items()if k!="snapshot"}==before["identities"][name],"query preserves all actual identities")
  observations.append(dict(repetition=e["repetition"],tensor=name,query=value,after=after));count["reference_queries"]+=1
 mutation=row["mutation"];need((mutation["operation"],mutation["value"],mutation["through"],mutation["shared_version_effect"])==("fill_",2,"mutator",True),"fixed independent typed mutation role")
 native.phase="case-%04d-shared-Version-mutation"%i
 need(native.run([(100,handles["mutator"],FILL_TWO[spec["dtype"]],1)])[0]["value"]==1,"actual legacy inline typed fill")
 audit(state,native,count,"mutation");mutated=group(state,native,handles,mutation["after"],"after fill",count)
 need(mutated["identities"]==before["identities"],"mutation retains every Tensor/Storage/Version/geometry identity")
 for name in handles:need(mutated["reference"]["tensors"][name]["version"]==before["reference"]["tensors"][name]["version"]+1,"one actual shared Version increment")
 count["version_mutations"]+=1;copies=[]
 need(len(row["copies"])==(1 if spec["storage_elements"]==0 else 0),"all and only fixed zero-Storage copy roles")
 for e in row["copies"]:
  native.phase="case-%04d-fresh-empty-copy"%i;y=native.run([(147,1,4,handles["source"])])[0]["value"]
  audit(state,native,count,"empty copy");out=observe(state,native,y,e["output"],"empty copy",count)
  rel=dict(same_tensor=y==handles["source"],same_storage=out["storage_handle"]==before["identities"]["source"]["storage_handle"])
  exact(rel,{k:e[k]for k in("same_tensor","same_storage")},"empty copy identities")
  need(out["version_handle"]!=before["identities"]["source"]["version_handle"],"fresh empty-copy Version")
  if out["geometry_hold"]:need(out["geometry_hold"]not in [r["geometry_hold"]for r in before["identities"].values()],"fresh copy geometry")
  native.run([(147,1,5,y)]);audit(state,native,count,"empty copy release");native.error([(147,1,2,y)],1)
  need(e["released_python_tensor"]is True,"fixed empty-copy wrapper release")
  remaining=group(state,native,handles,mutation["after"],"aliases after empty copy release",count)
  need(remaining==mutated,"empty copy/release preserves all alias states and identities")
  copies.append(dict(output=out,relations=rel,remaining=remaining));count["reference_copies"]+=1;count["stale_refusals"]+=1;count["released_tensors"]+=1
 releases=[];need([e["released"]for e in row["releases"]]==["mutator"]+spec["release_order"],"every original release order")
 for e in row["releases"]:
  name=e["released"];native.phase="case-%04d-release-%s"%(i,name);old=handles.pop(name)
  native.run([(147,1,5,old)]);audit(state,native,count,"release "+name);native.error([(147,1,2,old)],1)
  need(e["released_python_tensor"]is True,"fixed actual wrapper release")
  remaining=group(state,native,handles,e["remaining"],"remaining aliases",count)
  need(remaining["identities"]=={n:mutated["identities"][n]for n in handles},"release preserves every remaining identity")
  releases.append(dict(released=name,remaining=remaining));count["release_events"]+=1;count["stale_refusals"]+=1;count["released_tensors"]+=1
 need(not handles,"all actual aliases and source released")
 terminal=ctx["life"].counts(native.owner(),ctx["Memory"]);ctx["life"].assert_results(baseline,terminal,0)
 count["cases"]+=1;count["success"]+=1
 return dict(index=i,family=spec["family"],dtype=spec["dtype"],rank=spec["rank"],alias_role=spec["alias_role"],release_order=spec["release_order"],
  first_frame=first_frame,last_frame=native.frames,before=before,observations=observations,mutation=mutated,copies=copies,releases=releases,terminal_counts=terminal)
