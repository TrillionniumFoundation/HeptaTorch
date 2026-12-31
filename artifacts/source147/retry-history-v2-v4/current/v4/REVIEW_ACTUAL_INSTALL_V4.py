"""Read every exact transport byte and adapt the original full checker identities."""
import base64,hashlib,json,pathlib,subprocess,sys,zlib
ROOT=pathlib.Path(__file__).resolve().parent
A=ROOT/'actual-install'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def create(p,b):
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
def main():
 before=json.loads((A/'H_COMPRESSED_BEFORE.raw.json').read_bytes());after=json.loads((A/'H_COMPRESSED_AFTER.raw.json').read_bytes());assert before==after
 chunks=[];offset=0;receipts=[]
 for p in sorted((A/'transport').glob('H_PAGE_*.raw.json')):
  raw=p.read_bytes();j=json.loads(raw);b=base64.b64decode(j['data_base64'],validate=True)
  assert j['path']==before['path']and j['version']==before['version']and j['size']==before['size']and j['offset']==offset
  assert j['chunk_sha256']==pin(b)['sha256']and len(b)==min(65536,before['size']-offset)
  offset+=len(b);assert j['next_offset']==offset and j['eof']==(offset==before['size']);chunks.append(b);receipts.append(dict(path=str(p),**pin(raw)))
 zb=b''.join(chunks);assert len(chunks)==10 and pin(zb)==dict(bytes=607851,sha256='c645fb03e0f7e503104980934607403680c94873d7d0f1af5cdef07ee40ebb9e')
 assert before['size']==len(zb)and before['sha256']==pin(zb)['sha256']
 d=zlib.decompressobj();rb=d.decompress(zb,4965619)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(rb)==dict(bytes=4965618,sha256='91e39ca70ec474a5e4e241db1068bce023298d8f345306919b2dc8dc9bf2787a')
 create(A/'REPORT.json.zlib',zb);create(A/'REPORT.json',rb)
 create(A/'REPORT.json.zlib.envelope.json',enc(dict(schema='heptatorch.exact-binary-envelope.v1',original=pin(zb),decoded=pin(rb),encoding='base64',base64=base64.b64encode(zb).decode())))
 create(A/'TRANSPORT_COMPLETE_REVIEW.json',enc(dict(schema='heptatorch.current110.source147.exact-actual-transport-review.v4',status='PASS_COMPLETE_RAW_TRANSPORT_ONLY',before=before,after=after,pages=10,raw_receipts=receipts,whole_original_report=pin(rb),all_file_info_integers_preserved=True,SOURCE_admission=None)))
 old=(pathlib.Path('/workspace/heptatorch-source147-profile-repair-v3')/'VERIFY_ACTUAL_SOURCE147.v3.py').read_bytes()
 assert pin(old)==dict(bytes=9211,sha256='4e5d54e1c32ba7103531eef08bbc6013562e284ba7ebb5d6137db54f23df7f55')
 s=old.decode();edits=[]
 def change(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a));before=s.encode();at=before.index(a.encode());s=s.replace(a,b);edits.append(dict(offset=at,before=a,after=b,whole_before=pin(before),whole_after=pin(s.encode())))
 change("dict(bytes=4902464,sha256='ca7ba17de9b300dbeff3d0c5aca11cc0efaa0fb0be9305c544b8bd17eac90657')","dict(bytes=4965618,sha256='91e39ca70ec474a5e4e241db1068bce023298d8f345306919b2dc8dc9bf2787a')")
 change("dict(bytes=602438,sha256='46d79d19aa632d5d9074b6ed48369358843b12650ca4a4254fc080c421853459')","dict(bytes=607851,sha256='c645fb03e0f7e503104980934607403680c94873d7d0f1af5cdef07ee40ebb9e')")
 change("prepared/'MATERIALIZATION_REQUEST.v3.json'","prepared/'MATERIALIZATION_REQUEST.v4.json'")
 change("prepared/'MATERIALIZE_SOURCE147.v3.py'","prepared/'MATERIALIZE_SOURCE147.v4.py'")
 change("ns['H']+'/r56-current110-source147-v3.MATERIALIZATION_REQUEST.json'","ns['H']+'/r56-current110-source147-v4.MATERIALIZATION_REQUEST.json'")
 change("spec['previous_source147_v2_failure']['failure']+[spec['query_materialization_report']]","spec['previous_source147_v2_failure']['failure']+spec['previous_source147_v3_failure']['failure']+[spec['query_materialization_report']]")
 change('len(calls)==len(expected_calls)==4118','len(calls)==len(expected_calls)==4181')
 change('len(unique)==2058','len(unique)==2088')
 change("len(spec['fixed_inputs'])==2043","len(spec['fixed_inputs'])==2073")
 change('len(expected_dirs)==31','len(expected_dirs)==33')
 change("job='1a2cb203ccc-13a23-278c'","job='1a2cb2a8042-13a23-2894'")
 change('all_ordered_reads=4118,all_unique_input_records=2058,fixed_inputs_read_twice=2043,complete_closed_directories=31','all_ordered_reads=4181,all_unique_input_records=2088,fixed_inputs_read_twice=2073,complete_closed_directories=33')
 body=s.encode();value=body
 for e in reversed(edits):
  a,b=e['before'].encode(),e['after'].encode();at=e['offset'];assert pin(value)==e['whole_after']and value[at:at+len(b)]==b;value=value[:at]+a+value[at+len(b):];assert pin(value)==e['whole_before']
 assert value==old
 create(ROOT/'VERIFY_ACTUAL_SOURCE147.v4.py',body)
 create(ROOT/'ACTUAL_CHECKER_WHOLE_INVERSE.json',enc(dict(schema='heptatorch.current110.source147.actual-checker-whole-inverse.v4',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(body),whole_utf8=body.decode()),edits=edits,whole_inverse_verified=True,original_descriptor_and_publication_predicates_preserved=True,actual_SOURCE_executed=False)))
 p=subprocess.run([sys.executable,str(ROOT/'VERIFY_ACTUAL_SOURCE147.v4.py')],capture_output=True,text=True)
 create(A/'CHECKER_PROCESS_01.json',enc(dict(argv=[sys.executable,str(ROOT/'VERIFY_ACTUAL_SOURCE147.v4.py')],exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)))
 print(p.stdout,end='');print(p.stderr,end='',file=sys.stderr);assert p.returncode==0
if __name__=='__main__':main()
