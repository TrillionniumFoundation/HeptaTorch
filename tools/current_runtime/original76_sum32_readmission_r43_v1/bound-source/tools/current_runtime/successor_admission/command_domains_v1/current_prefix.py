"""Exact original prefix partition plus proved whole new unary57 callee."""
import sys,types,hashlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("current prefix exact extension: "+m)
def prove(a,h,G,contents):
 C=sys.modules["_heptatorch_original_command_v1_original_routes"];L=sys.modules["_heptatorch_original_command_v1_lemmas"]
 D=sys.modules["_heptatorch_original_command_v1_unary_delta"]
 unary=D.prove(a,h,G,C,L)
 need(unary["status"]=="PASS_COMPLETE_CURRENT_UNARY57_ORIGINAL_NONF64_PREFIX","whole actual new prefix source proof")
 before=contents["prefix.py"]
 anchor=b"        def f64(args):need(args==(state,node),'proved old dtype geometry');return 0\n"
 addition=b"        def unary57(args):\n            need(args==(request,output,state,record,at),'complete new unary57 argument identity');return 0\n"
 first=before.replace(anchor,anchor+addition,1);old=b"'rankn_previous_scalar_peek_public':peek,'f64ad_geometry':f64}"
 new=b"'rankn_previous_scalar_peek_public':peek,'f64ad_geometry':f64,'unary57_try_command_v1':unary57}"
 need(before.count(anchor)==1 and first.count(old)==1,"one complete original callee binding")
 derived=first.replace(old,new,1);need(derived.replace(new,old,1).replace(anchor+addition,anchor,1)==before,"entire original prefix proof unchanged except proved additive callee")
 m=types.ModuleType("_heptatorch_current_prefix_complete_variant");m.__file__=str(Path(__file__).with_name("prefix.py"));sys.modules[m.__name__]=m;exec(compile(derived,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 CP=sys.modules["_heptatorch_original_command_v1_command_prelude"]
 CD=sys.modules["_heptatorch_original_command_v1_current_delta"]
 normalized_command,prelude=CP.prove(a,h,G,C,CD)
 normalized=dict(a);normalized["command"]=normalized_command
 result=m.prove(normalized,h,G)
 result["complete_actual_command_prelude"]=prelude
 need(result["cases"]==1824,"all complete original prefix partitions")
 result["complete_current_unary57_proof"]=unary
 result["whole_original_prefix_inverse"]=dict(original_bytes=len(before),original_sha256=sha(before),derived_bytes=len(derived),derived_sha256=sha(derived),whole_inverse_exact=True,edits=[dict(before=anchor.decode(),after=(anchor+addition).decode()),dict(before=old.decode(),after=new.decode())],original_predicates_removed=False)
 return result
