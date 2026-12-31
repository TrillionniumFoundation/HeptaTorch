"""Keep the original full install checker and extend exact v5 observation sequence."""
import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
V4=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v4')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 old=(V4/'VERIFY_ACTUAL_SOURCE147.v4.py').read_bytes();s=old.decode();changes=[]
 def replace(a,b,count=None):
  nonlocal s
  n=s.count(a);assert n>0 and(count is None or n==count),(a,n,count)
  for _ in range(n):
   at=s.index(a);before=s;s=s[:at]+b+s[at+len(a):];changes.append(dict(offset=at,before=a,after=b,whole_before=pin(before.encode()),whole_after=pin(s.encode())))
 replace('bytes=4965618,sha256=\'91e39ca70ec474a5e4e241db1068bce023298d8f345306919b2dc8dc9bf2787a\'','bytes=6411220,sha256=\'18dff4459f1dc3a19aff7e91e7ffc092543cd122a06e9dec39532e6ce3212080\'',1)
 replace('bytes=607851,sha256=\'c645fb03e0f7e503104980934607403680c94873d7d0f1af5cdef07ee40ebb9e\'','bytes=772223,sha256=\'b59d9d7e2a54f1ecb76074725956aaaadf699067c3c2cbcdcfb74e215f8683cb\'',1)
 replace('MATERIALIZATION_REQUEST.v4.json','MATERIALIZATION_REQUEST.v5.json',1);replace('MATERIALIZE_SOURCE147.v4.py','MATERIALIZE_SOURCE147.v5.py',1);replace('source147-v4.MATERIALIZATION_REQUEST.json','source147-v5.MATERIALIZATION_REQUEST.json',1)
 replace(' expected_calls=[request_row'," entity_report=read_json(ROOT/'actual-entity-observation/REPORT.json');entity_index={x['logical']['path']:x['actual']for x in entity_report['initial_all1046_reads']}\n expected_calls=[request_row",1)
 replace("+spec['previous_source147_v3_failure']['failure']+[spec['query_materialization_report']]","+spec['previous_source147_v3_failure']['failure']+spec['previous_source147_v4_failure']['failure']+list(spec['current_entity_observation']['documents'].values())+[x['actual']for x in entity_report['initial_all1046_reads']]+[entity_index[x['logical']]for x in entity_report['final_all1046_reads']]+[spec['query_materialization_report']]",1)
 replace('4181','6402',2);replace('2088','2140',2);replace('2073','2125',2);replace('len(expected_dirs)==33','len(expected_dirs)==36',1);replace('complete_closed_directories=33','complete_closed_directories=36',1)
 replace(' expected_dirs='," entity_keys=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')\n for observed in entity_report['initial_all1046_reads']:\n  assert unique[observed['actual']['path']]['stat']==[observed['actual_entity'][k]for k in entity_keys]\n expected_dirs=",1)
 replace('H_STATUS_00.raw.json','H_STATUS_01.raw.json',1);replace('H_STREAMS_00.raw.json','H_STREAMS_01.raw.json',1);replace('1a2cb2a8042-13a23-2894','1a2cb568d24-13a23-2d30',1)
 replace('all_nine_POSIX_descriptor_integers_preserved=True,','all1046_current_entities_match_fresh_actual_observations=True,additional_entity_configuration_inverse_checked=True,all_nine_POSIX_descriptor_integers_preserved=True,',1)
 ast.parse(s);back=s
 for e in reversed(changes):
  assert pin(back.encode())==e['whole_after']and back[e['offset']:e['offset']+len(e['after'])]==e['after'];back=back[:e['offset']]+e['before']+back[e['offset']+len(e['after']):];assert pin(back.encode())==e['whole_before']
 assert back.encode()==old
 proof=dict(schema='heptatorch.actual-source147-checker-v5-whole-inverse.v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(s.encode()),whole_utf8=s),edits=changes,whole_forward_reverse_verified=True,all_original_gate_and_resource_checks_retained=True,additional_exact_ordered_actual_observation_reads=2092,full_SOURCE_admission=None)
 (ROOT/'VERIFY_ACTUAL_SOURCE147.v5.py').write_text(s);(ROOT/'ACTUAL_CHECKER_WHOLE_INVERSE.json').write_bytes(enc(proof));print(json.dumps(dict(checker=pin(s.encode()),exact_edits=len(changes),expected_ordered_reads=6402,expected_unique=2140,fixed=2125,closed=36)))
if __name__=='__main__':main()
