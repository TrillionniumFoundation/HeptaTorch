"""Complete static release closure inventory, explicitly not a frame proof."""
import json
from ssa_paths import ASSIGN,body_parse,pin
STOPS={'dptr','getw','putw','so_uget','so_uput','so_rget','getr','so_copy_range','so_fill_range','memory_fill','object_address','terror'}
WRITERS={'putw','so_uput','memory_fill','so_fill_range','so_copy_range'}
def inventory(D,Q,E):
 todo=[E['graph_node_release'],E['tensor_row_release']];seen=set();rows=[]
 while todo:
  key=todo.pop()
  if key in seen or key[1]in STOPS:continue
  seen.add(key);body=D[key];_,_,_,blocks=body_parse(body);calls=[];direct=[]
  for label,(_,lines)in blocks.items():
   for position,line in enumerate(lines):
    m=ASSIGN.fullmatch(line)
    if not m:continue
    if m[2]=='call':
     target=Q[(key,json.loads(m[4])['function'])];calls.append(dict(block=label,position=position,target=list(target),instruction=line));todo.append(target)
    elif m[2].startswith('buffer.')and m[2]not in('buffer.load','buffer.len'):
     direct.append(dict(block=label,position=position,operation=m[2],instruction=line))
  rows.append(dict(key=list(key),body=pin(body),complete_call_sites=calls,direct_buffer_effects=direct,
    contains_literal200=b'{"value":200}'in body,
    calls_a_memory_writer=any(c['target'][1]in WRITERS for c in calls)))
 rows.sort(key=lambda r:r['key'])
 return dict(schema='heptatorch.ng3951.record84-release-closure-inventory.v1',
  status='COMPLETE_STATIC_INVENTORY_NOT_A_RELEASE_OWNERSHIP_FRAME_PROOF',
  roots=['graph_node_release','tensor_row_release'],functions=len(rows),complete_functions=rows,
  explicit_modular_stops=sorted(STOPS),direct_writer_functions=[r['key']for r in rows if r['calls_a_memory_writer']or r['direct_buffer_effects']],
  literal_search_is_not_alias_or_effect_proof=True,
  new_result_reference_ownership_imports_discharged=False,source33_admitted=False)
