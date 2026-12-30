"""Append a fifth exact source endpoint without changing the four parent gates."""
from pathlib import Path
import ast,hashlib,json

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent.parent/'precision-copy112-supervised65-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b)

def main():
 before=(PARENT/'COPY112_SOURCE_BINDING.append.py').read_bytes()
 assert pin(before)==dict(bytes=12231,sha256='c5948a6359204037d4ca934a44d0007f16c9fc1838d676fe5424e26a2afa7074')
 current=before;steps=[]
 def change(label,a,b,count=1):
  nonlocal current
  a,b=a.encode(),b.encode();assert a!=b and current.count(a)==count,(label,current.count(a),count)
  for _ in range(count):
   at=current.index(a);new=current[:at]+b+current[at+len(a):]
   steps.append(dict(label=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(current),after=pin(new)));current=new
 change('five-source explanation','# Preserve and execute the full logical_not, unified and numeric parent gates.','# Preserve and execute the complete copy112, logical_not, unified and numeric parent gates.')
 change('capture complete four-parent entry','_copy112_parent_verify_inputs','_complex_copy_parent_verify_inputs',2)
 change('new actual-report entry','verify_actual_copy112_preparation','verify_actual_complex_copy_preparation',2)
 change('retain complete previous actual-report validator','return verify_actual_logical_not_preparation(S,proof,actual_rows)','return verify_actual_copy112_preparation(S,proof,actual_rows)')
 change('new original MCP parser namespace','copy112_tool_json','complex_copy_tool_json',4)
 change('new original stream parser namespace','copy112_stream_bytes','complex_copy_stream_bytes',3)
 change('new exact source execution entry','verify_copy112_execution','verify_complex_copy_execution',2)
 change('distinct future fixed endpoint','COPY112_FROZEN','COMPLEX_COPY_FROZEN',3)
 change('exact complete four-parent fixed endpoint','LOGICAL_NOT_FROZEN','COPY112_FROZEN',4)
 change('fresh source launch identity','r54-copy112-autograd-source110-materialization-v1','r54-copy112-complex-logical-not-source110-materialization-v1')
 change('three changed current members in observed stdout','source_members=110,changed_members=6,full_SOURCE_admission=None','source_members=110,changed_members=3,full_SOURCE_admission=None')
 change('unbound denial remains before any read','genuine complete copy112 preparation must be bound before any read','genuine complete complex-copy preparation must be bound before any read')
 change('five distinct path identities','one identity across all four source endpoints','one identity across all five source endpoints')
 change('new derivation module identity','complete_copy112_materializer_readonly_derivation','complete_complex_copy_materializer_readonly_derivation')
 change('three changed current members','proof["source_members"]==110 and proof["changed_members"]==6 and proof["unchanged_members"]==104','proof["source_members"]==110 and proof["changed_members"]==3 and proof["unchanged_members"]==107')
 change('three-function scope label','complete seven-function source population','complete three-function complex source population')
 change('current actual source handoff schema','r54.copy112-autograd.complete110-materialization-handoff.v1','r54.copy112-complex-logical-not.complete110-materialization-handoff.v1')
 change('complete current source count tuple','dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64)','dict(functions=4470,blocks=44425,instructions=211740,external_calls=26562,unit_count=64)')
 change('exact current three physical members',
        'expected_members=sorted(("source82",n.removeprefix("source82/"))for n in D.FROZEN["changed_members"])',
        'expected_members=sorted(("source82","tools/current_runtime/source/"+n)for n in("runtime.hepta","units/scan3920v1_08.hepta","manifest.json"))')
 change('complete source member population','and len(expected_members)==6 and len(relations)==110,"only runtime/four fixed units/manifest change"','and len(expected_members)==3 and len(relations)==110,"only runtime/unit08/manifest change"')
 change('accurate composition predecessor label','entire logical_not/current composition inverse','entire copy112/current composition inverse')
 change('accurate actual predecessor label','entire actual logical_not parent retained','entire actual copy112 parent retained')
 change('107 original files retained','relation["all104_unchanged"]','relation["all107_unchanged"]')
 change('4467 original functions retained','relation["unchanged_function_count"]==4463','relation["unchanged_function_count"]==4467')
 change('new exact function and unchanged-copy witnesses',
 ''' expected_functions=sorted(("retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid",
      "gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"))
 need(relation["actual_changed_functions"]==expected_functions
      and relation["complete64_external_call_occurrences"]==dict(before=26479,after=26562),"all seven changed original functions and all current calls")
 need(set(relation["preserved_logical_not_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"},"both actual logical_not function bodies retained")''',
 ''' expected_functions=sorted(("rankn_logical_not_common_tensor","rankn_logical_not_fill","rankn_logical_not_value"))
 need(relation["actual_changed_functions"]==expected_functions
      and relation["complete64_external_call_occurrences"]==dict(before=26562,after=26562),"all three current complex functions and all current calls")
 copy_functions={"retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid","gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"}
 patch=parse(files["PATCH_WITH_WHOLE_INVERSES.json"])
 need(set(relation["preserved_copy_functions"])==copy_functions and relation["preserved_copy_functions"]==patch["preserved_copy_functions"],"all seven complete actual copy bodies retained")
 for name,witness in relation["preserved_copy_functions"].items():
  need(pin(witness["whole_utf8"].encode())==witness["pin"],"whole unchanged copy witness identity")''')
 change('new complete source relation schema','r54.copy112-autograd.complete110-source-binding.v1','r54.copy112-complex-logical-not.complete110-source-binding.v1')
 change('five source endpoints status','PASS_RECOMPUTED_FOUR_COMPLETE110_SOURCE_ENDPOINTS_ONLY','PASS_RECOMPUTED_FIVE_COMPLETE110_SOURCE_ENDPOINTS_ONLY')
 change('current relation distinguished from prior copy relation','copy112_source_relation=relation','complex_logical_not_source_relation=relation')
 change('new complete relation preserved population',
        'all104_unchanged=True,\n      all28_client_bytes_identical=True,changed_source_files=6,changed_functions=7,both_logical_not_bodies_retained=True,',
        'all107_unchanged=True,\n      all28_client_bytes_identical=True,changed_source_files=3,changed_functions=3,all_seven_copy_bodies_retained=True,')
 change('retain all four real parent source records',
        'preparation_proof=proof,actual_preparation=S,logical_not_parent_actual_preparation=prior["actual_preparation"],',
        'preparation_proof=proof,actual_preparation=S,copy112_parent_actual_preparation=prior["actual_preparation"],\n      logical_not_parent_actual_preparation=prior["logical_not_parent_actual_preparation"],')
 ast.parse(current);r=current
 for e in reversed(steps):
  assert pin(r)==e['after'];o=e['offset'];a=e['removed'].encode();b=e['inserted'].encode();assert r[o:o+len(b)]==b;r=r[:o]+a+r[o+len(b):];assert pin(r)==e['before']
 assert r==before
 put(HERE/'COMPLEX_COPY_SOURCE_BINDING.append.py',current)
 put(HERE/'SOURCE_APPEND_WHOLE_INVERSE.json',enc(dict(schema='r54.complex-copy.source-append-whole-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(current),whole_utf8=current.decode()),steps=steps)))
 print(json.dumps(dict(status='PASS_FIFTH_SOURCE_GATE_APPEND_SOURCE_ONLY',append=pin(current),steps=len(steps))))

if __name__=='__main__':main()
