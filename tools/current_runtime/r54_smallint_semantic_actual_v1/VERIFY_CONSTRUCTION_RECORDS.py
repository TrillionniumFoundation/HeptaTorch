"""Audit all actual stable input records and sixteen unchanged rejection records."""
import hashlib,json,stat,sys
from pathlib import Path
EXPECTED=[('function-body-byte','all whole function endpoints'),('after-body-repinned-without-edits','all exact function edits'),('missing-current-function-row','every current4470 definition must be reproduced'),('removed-whole-edit-chain','all exact function edits'),('helper-collides-with-original','complete fresh helper'),('helper-body-byte','complete fresh helper'),('missing-current-helper','every current4470 definition must be reproduced'),('duplicate-json-key','duplicate JSON key')]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main(directory):
 d=Path(directory);rb=(d/'COMPLETE_INPUT_READBACK.json').read_bytes();nb=(d/'COMPLETE_CONSTRUCTION_NEGATIVES.json').read_bytes()
 need(pin(rb)==dict(bytes=299115,sha256='90e934688f9687473d221cf3946b4548bbe3e8fd9bbfddf02b6e2d856d1a46bf'),'exact entire actual input report')
 need(pin(nb)==dict(bytes=1429596,sha256='8e32dc865749ec99dbd1645f3011627839f82a7bdadb15f28cd453553da74d7a'),'exact entire actual control report')
 r=json.loads(rb);n=json.loads(nb)
 need(set(r)=={'all_complete_final_reads','inputs','reads'}and r['all_complete_final_reads']is True,'entire stable reader result schema')
 need(len(r['inputs'])==240 and len(r['reads'])==480,'complete input and read populations')
 rows={}
 for entry in r['inputs']:
  need(set(entry)=={'row','stat'},'whole stable input entry');row=entry['row'];s=entry['stat'];p=row['path']
  need(set(row)=={'path','bytes','sha256'}and p not in rows,'unique exact physical row')
  need(len(s)==9 and all(type(x)is int for x in s),'all original nine integer stat fields')
  need(stat.S_ISREG(s[2])and s[3]==1 and s[6]==row['bytes'],'regular single-link exact size');rows[p]=entry
 observed={False:[],True:[]}
 for entry in r['reads']:
  need(set(entry)=={'final','identity','path'}and type(entry['final'])is bool,'whole actual read entry');p=entry['path']
  need(p in rows and entry['identity']=={k:rows[p]['row'][k]for k in('bytes','sha256')},'every actual full read binds fixed row');observed[entry['final']].append(p)
 wanted=[e['row']['path']for e in r['inputs']]
 need(observed[False]==wanted and observed[True]==wanted,'all240 whole initial and final reads in recorded order')
 need([x['final']for x in r['reads']]==[False]*240+[True]*240,'complete initial pass then complete final pass')
 groups={}
 for name in('previous','current'):
  group=n[name]
  need(group['schema']=='r54.c8fd.complete-semantic-construction-negative-controls.v1'and group['count']==8,'original exact negative group')
  need(group['semantic_model_executed']is False and group['native_executed']is False,'construction-only control scope')
  need([(x['label'],x['error']['text'])for x in group['controls']]==EXPECTED,'all original labels, order and refusal predicates')
  for c in group['controls']:
   need(c['rejected']is True and c['error']['type']=='AssertionError','actual original assertion refusal')
   if c['label']=='duplicate-json-key':need(c['complete_input_utf8']=='{"functions":{},"functions":{}}'and pin(c['complete_input_utf8'].encode())==c['complete_input'],'entire duplicate-key original mutant')
   else:need(set(c['complete_mutated_specification'])=={'bytes','sha256'}and type(c['complete_change'])is dict,'whole original mutant pin and complete mutation record')
  groups[name]=dict(original_union=group['original_complete_union'],labels=[x['label']for x in group['controls']],error_predicates=[x['error']for x in group['controls']],whole_group=pin(enc(group)))
 need(groups['previous']['original_union']==dict(bytes=4818497,sha256='4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a'),'complete predecessor130 union')
 need(groups['current']['original_union']==dict(bytes=4854109,sha256='e75c50615693171e5a9d54aaf856dd7d0dc5f63da8d0cdc21c6f7997a30208e8'),'complete current132 union')
 result=dict(schema='r54.smallint.actual-input-and-negative-record-review.v1',status='PASS_ALL240_INPUTS_480_READS_AND_ORIGINAL16_REJECTIONS',checker=pin(Path(__file__).read_bytes()),input_report=pin(rb),negative_report=pin(nb),stable_inputs=240,whole_reads=480,all_nine_stat_integer_fields_preserved=True,groups=groups,semantic_models_executed=False,mutation_replay_performed_by_this_custody_checker=False,full_SOURCE_admission=None)
 out=d/'COMPLETE_RECORD_REVIEW.json';body=enc(result)
 if out.exists():need(out.read_bytes()==body,'existing entire record review')
 else:out.write_bytes(body)
 print(json.dumps(dict(status=result['status'],report=pin(body)),sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
