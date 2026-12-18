"""Join the whole fixed training3168 and high-rank3227 HIA populations."""
import hashlib,re
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PINS={"base":dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"),"training":dict(bytes=10356583,sha256="d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09"),"rankn":dict(bytes=10640117,sha256="629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39")}
CONFLICTS={"binary","command_argument","dtype_original_graph_node_release","f64ad_backward","f64elementary3112_input_valid","f64inplacead_node_valid","f64sgd2971_step","f64sgd2971_value","sgd","tensor_row_release"}
KEEP_RANKN={"command_argument","dtype_original_graph_node_release","tensor_row_release","f64elementary3112_input_valid","f64inplacead_node_valid"}
READONLY=("f64binaryad_node_valid","f64sgd3150_empty_leaf","f64sgd3150_layout_admitted","f64opt3147_parameter_valid","f64clonejoin_parent_valid","f64elementary3112_input_valid","f64inplacead_node_valid")
def need(x,message):
 if not x:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def bodies(raw,count):
 need(raw.startswith(HEADER),"whole HIA envelope");cursor=len(HEADER);result={}
 for m in FUNCTION.finditer(raw):
  name=m[1].decode();need(m.start()==cursor and name not in result,"every top-level byte and unique function")
  result[name]=m[0];cursor=m.end()
 need(cursor==len(raw) and len(result)==count,"whole population and EOF")
 return result
def renamed(body,old,new):
 a=("fn "+old+"(").encode();b=("fn "+new+"(").encode()
 need(body.startswith(a) and body.count(a)==1,"one declaration-only alias")
 result=body.replace(a,b,1);need(result.replace(b,a,1)==body,"whole declaration inverse")
 return result
def edit(raw,steps):
 result=raw
 for before,after,count in steps:
  need(result.count(before)==count,"whole counted HIA edit");result=result.replace(before,after)
 inverse=result
 for before,after,count in reversed(steps):
  need(inverse.count(after)==count,"whole counted HIA inverse");inverse=inverse.replace(after,before)
 need(inverse==raw,"complete original body recovered")
 return result
def generate(base_raw,training_raw,rankn_raw):
 for name,raw in (("base",base_raw),("training",training_raw),("rankn",rankn_raw)):need(pin(raw)==PINS[name],"fixed whole parent "+name)
 base=bodies(base_raw,3112);low=bodies(training_raw,3168);high=bodies(rankn_raw,3227)
 need(set(base)<=set(low) and set(base)<=set(high),"both parents retain common base")
 conflicts={n for n in low.keys()&high.keys() if low[n]!=high[n] and low[n]!=base.get(n) and high[n]!=base.get(n)}
 need(conflicts==CONFLICTS,"exact ten complete conflicts")
 current=dict(high)
 for name,body in low.items():
  if name not in high or (body!=high[name] and body!=base.get(name) and name not in KEEP_RANKN):current[name]=body
 aliases={}
 for public,old_alias in (("command_argument","f64clonejoin_previous_argument"),("tensor_row_release","f64binaryad_previous_tensor_row_release"),("dtype_original_graph_node_release","f64binaryad_previous_dtype_original_graph_node_release")):
  fallback="ranknmmad3128_previous_"+public
  need(renamed(low[old_alias],old_alias,fallback)==high[fallback],"entire high fallback survives in training parent")
  current[fallback]=renamed(low[public],public,fallback)
  need(current[public]==high[public],"entire high-rank outer wrapper retained")
  aliases[fallback]=dict(original_alias=old_alias,original=pin(high[fallback]),replacement=pin(current[fallback]),public_wrapper_unchanged=True)
 for public,alias in (("binary","f64binaryad_previous_binary"),("sgd","f64sgd3150_previous_sgd")):
  need(renamed(low[alias],alias,public)==high[public],"entire high public predecessor retained")
 need(renamed(low["f64sgd3146_previous_value"],"f64sgd3146_previous_value","f64sgd2971_value")==high["f64sgd2971_value"],"whole pre-NaN SGD arithmetic retained")
 for public in ("f64elementary3112_input_valid","f64inplacead_node_valid"):
  alias="f64mixed3118_previous_"+public
  need(renamed(high[alias],alias,public)==low[public],"whole narrow validator retained inside broad mixed validator")
  need(current[public]==high[public],"whole mixed computed-clone validation retained")

 canonical=low["f64savedjoin_previous_canonical_backward"]
 target="f64clonejoin_previous_backward"
 selected=low[target].split(b"block saved_join_select(",1)[1].split(b"block requires(",1)[0]
 selected=b"block saved_join_select("+selected
 before=b"  branch v3 requires(start_s,start_node,start_seed,start_retain) unsupported(start_s)\n"
 after=b"  branch v3 saved_join_select(start_s,start_node,start_seed,start_retain) unsupported(start_s)\n"+selected
 select_steps=[(before,after,1)]
 need(edit(renamed(canonical,"f64savedjoin_previous_canonical_backward",target),select_steps)==low[target],"every original saved-join selection byte accounted for")
 current[target]=edit(renamed(high["f64ad_backward"],"f64ad_backward",target),select_steps)
 saved="f64savedjoin_canonical_backward"
 saved_steps=[(b'"function":"f64ad_seed"',b'"function":"f64seedstride_seed"',1),(b'"function":"f64ad_accumulate"',b'"function":"f64savedfix_accumulate"',2)]
 need(edit(renamed(canonical,"f64savedjoin_previous_canonical_backward",saved),saved_steps)==low[saved],"every original private seed and Saved accumulation byte accounted for")
 current[saved]=edit(renamed(high["f64ad_backward"],"f64ad_backward",saved),saved_steps)
 for name,steps in ((target,select_steps),(saved,saved_steps)):
  back=current[name]
  for a,b,count in reversed(steps):back=back.replace(b,a)
  need(renamed(back,name,"f64ad_backward")==high["f64ad_backward"],"whole computed flag initialization, clone selection and every loop backedge recovered")
  need(b"loop_computed:u64" in current[name] and b'"function":"f64mixed3128_linear_step"' in current[name],"complete computed-gradient loop in both private backward paths")

 added=[n for n in low if n not in high];changed=[n for n in high if current[n]!=high[n]]
 need(len(added)==44 and len(current)==3271,"complete union function population")
 suffix=b"".join(current[n] for n in added);candidate=rankn_raw
 for name in changed:
  need(candidate.count(high[name])==1,"unique complete high-parent replacement");candidate=candidate.replace(high[name],current[name],1)
 candidate+=suffix;need(bodies(candidate,3271)==current,"exact complete emission")
 inverse=candidate[:-len(suffix)]
 for name in reversed(changed):
  need(inverse.count(current[name])==1,"unique complete source inverse");inverse=inverse.replace(current[name],high[name],1)
 need(inverse==rankn_raw,"every high-rank3227 parent byte recovered")
 changed_low=[n for n in low if current[n]!=low[n]]
 recovered_low=HEADER+b"".join(low[n] if n in changed_low else current[n] for n in low)
 need(recovered_low==training_raw,"every training3168 byte recovered by complete ordered function projection")
 need(all(current[n]==high[n] for n in high if n not in changed),"all other high-rank functions unchanged")
 need(all(current[n]==low[n] for n in low if n not in changed_low),"all other training functions unchanged")
 return candidate,dict(schema="heptatorch.f64-training-rankn3271.graft.v1",parents=PINS,source=pin(candidate),functions=3271,conflicts=sorted(conflicts),changed_high=changed,added=added,changed_training=changed_low,high_parent_complete_inverse=True,training_parent_complete_ordered_projection=True,rankn_outer_fallback_aliases=aliases,computed_backward_full_body_inverse=True,original_private_seed_and_saved_accumulation_retained=True,changed_high_bodies={n:dict(original=pin(high[n]),current=pin(current[n])) for n in changed},changed_training_bodies={n:dict(original=pin(low[n]),current=pin(current[n])) for n in changed_low},native_executed=False,numerically_qualified=False)
