"""Exercise the exact newly added source-relation check against fixed whole inputs."""
import copy,hashlib,json,types
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-word-copy-formal-v1')
PACKAGE=Path('/tmp/heptatorch-owner-word-copy-formal-v1/formal-v11/package')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 path=PACKAGE/'tests/current110_query_journal_word_copy/CHECK_FORMAL.py';code=path.read_bytes();M=types.ModuleType('_formal_relation_refusals');M.__file__=str(path);exec(compile(code,str(path),'exec'),M.__dict__)
 source=ROOT/'checkpoint/06-COMPLETE_SOURCE_RELATION.json';raw=source.read_bytes();R=json.loads(raw);original=R['before']['whole_utf8'].encode();candidate=R['after']['whole_utf8'].encode()
 good=M.check_owner_relation(raw,original,candidate);negative=[]
 cases=[
 ('omit one published v11 source edit',lambda d:d['steps'].pop()),
 ('change complete candidate body',lambda d:d['after'].__setitem__('whole_utf8',d['after']['whole_utf8']+'x')),
 ('change exact published source offset',lambda d:d['steps'][2].__setitem__('offset',d['steps'][2]['offset']+1)),
 ('replace the published inverse wrapper',lambda d:d.__setitem__('published_word_copy_inverse_utf8',d['published_word_copy_inverse_utf8']+' ')),
 ('substitute a different prior relation',lambda d:d['prior_complete_relation'].__setitem__('sha256','0'*64)),
 ('claim canonical was modified',lambda d:d.__setitem__('canonical_modified',True)),
 ('change a whole earlier source edit',lambda d:d['steps'][0].__setitem__('before_utf8',d['steps'][0]['before_utf8']+'x')),
 ('transfer a prior native qualification',lambda d:d.__setitem__('native_qualification',True))]
 for label,change in cases:
  bad=copy.deepcopy(R);change(bad)
  try:M.check_owner_relation(enc(bad),original,candidate)
  except (AssertionError,KeyError,TypeError,ValueError)as e:negative.append(dict(case=label,error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError('accepted mutated relation '+label)
 assert path.read_bytes()==code and source.read_bytes()==raw and len(negative)==8
 report=dict(schema='heptatorch.word-copy-v11.complete-relation-refusals.v1',status='PASS_ORIGINAL_COMPLETE_RELATION_AND8_REFUSALS',checker=pin(code),whole_relation=pin(raw),positive=good,negative_controls=negative,native_executed=False,formal_CI_qualification=None)
 output=ROOT/'V11_RELATION_REFUSALS.json'
 with output.open('xb')as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],negative_controls=len(negative),report=pin(enc(report))),sort_keys=True))
if __name__=='__main__':main()
