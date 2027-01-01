#!/usr/bin/env python3
"""Derive a future emitter; leave the original workflow, manifest, and TRIGGER untouched."""
import ast, hashlib, json
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/composed-full65-lossless-log-v2'
OLD=B/'precision/composed-alpha-full65-ci-v1/local-checkout-v1/tools/current_runtime/composed_public_optimizers_alpha_ci_v1/EMIT_RESULT_LOG.py'
OLD_PIN=(10730,'9681eb65822ab4af3a050627b5eaa5f9e071e8afc5eb15fdc745774fe8ba989a')
NEW_RECORD='''def record(kind,body):
    global TRANSCRIPT_BYTES
    raw=("HEPTATORCH_COMPOSED_ALPHA_FULL65_TRANSPORT_V1 "+json.dumps({"record":kind,**body},sort_keys=True,separators=(",",":"),allow_nan=False)+"\\n").encode("utf-8")
    need(TRANSCRIPT_BYTES+len(raw)<=ENCODED_STDOUT_CAP,"bounded encoded transcript before append")
    TRANSCRIPT.append(raw);TRANSCRIPT_BYTES+=len(raw)
'''
NEW_HELPERS='''def pack_record(kind,body):
    print("HEPTATORCH_COMPOSED_ALPHA_FULL65_PACK_V2 "+json.dumps({"record":kind,**body},sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
def flush_pack(c0,start):
    global PACK_STARTED
    need(not PACK_STARTED,"one pack emission attempt")
    PACK_STARTED=True
    raw=b"".join(TRANSCRIPT)
    need(len(raw)==TRANSCRIPT_BYTES and 0<len(raw)<=ENCODED_STDOUT_CAP,"whole bounded original encoded stdout")
    packed=zlib.compress(raw,6)
    need(len(packed)<=ENCODED_STDOUT_CAP+65536,"bounded zlib transport")
    decoder=zlib.decompressobj();restored=decoder.decompress(packed,len(raw)+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==raw,"whole zlib reverse, exact EOF and no tail")
    raw_pin,packed_pin=pin(raw),pin(packed)
    count=(len(packed)+CHUNK-1)//CHUNK
    common={"schema":"heptatorch.composed-alpha.exact-stdout-zlib-pack.v2","encoding":"zlib+base64","raw_stdout":raw_pin,"compressed":packed_pin,"chunk_bytes":CHUNK,"chunk_count":count,"encoded_stdout_cap":ENCODED_STDOUT_CAP,"decoded_original_cap":CAP}
    pack_record("PACK_BEGIN",common)
    for sequence,offset in enumerate(range(0,len(packed),CHUNK)):
        block=packed[offset:offset+CHUNK]
        pack_record("PACK_CHUNK",{"sequence":sequence,"offset":offset,**pin(block),"base64":base64.b64encode(block).decode("ascii")})
    c2=resource.getrusage(resource.RUSAGE_SELF)
    cpu=(c2.ru_utime-c0.ru_utime)+(c2.ru_stime-c0.ru_stime);wall=time.monotonic()-start
    need(cpu<=30 and wall<=45,"original total emitter budget includes compression and complete output")
    pack_record("PACK_END",{**common,"whole_inner_stdout_roundtrip":True,"CPU_seconds":cpu,"wall_seconds":wall,"transport_complete":True})
'''
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete exclusive prepared file')
 need(p.read_bytes()==b,'whole prepared readback')
def main():
 raw=OLD.read_bytes();need((len(raw),pin(raw)['sha256'])==OLD_PIN,'whole original emitter')
 before=raw.decode();after=before;edits=[]
 def edit(a,b):
  nonlocal after
  need(after.count(a)==1 and a!=b,'single complete edit');after=after.replace(a,b,1);edits.append(dict(before=a,after=b))
 edit('import argparse,base64,hashlib,json,os,re,resource,signal,stat,sys,time','import argparse,base64,hashlib,json,os,re,resource,signal,stat,sys,time,zlib')
 edit('CHUNK=24576\n','CHUNK=24576\nENCODED_STDOUT_CAP=16777216 # bound on the existing base64/JSON framing, not a larger decoded payload allowance\nTRANSCRIPT=[]\nTRANSCRIPT_BYTES=0\nPACK_STARTED=False\n')
 nodes={n.name:ast.get_source_segment(before,n)+'\n'for n in ast.parse(before).body if isinstance(n,ast.FunctionDef)}
 edit(nodes['record'],NEW_RECORD)
 edit('def main():\n',NEW_HELPERS+'def main():\n')
 edit('        signal.alarm(0);return 0\n','        flush_pack(c0,start)\n        signal.alarm(0);return 0\n')
 edit('        record("TRANSPORT_FAILURE",failure);return 1\n','        try:\n            record("TRANSPORT_FAILURE",failure);flush_pack(c0,start)\n        except BaseException as transport_error:\n            pack_record("PACK_FAILURE",{"schema":"heptatorch.composed-alpha.exact-stdout-zlib-pack-failure.v2","status":"FAIL","error_type":type(transport_error).__name__,"error":str(transport_error),"transport_complete":False})\n        return 1\n')
 restored=after
 for e in reversed(edits):need(restored.count(e['after'])==1,'single inverse');restored=restored.replace(e['after'],e['before'],1)
 need(restored==before,'whole original inverse');compile(after,'EMIT_RESULT_LOG.v2.py','exec')
 newnodes={n.name:ast.get_source_segment(after,n)+'\n'for n in ast.parse(after).body if isinstance(n,ast.FunctionDef)}
 same=[n for n in nodes if nodes[n]==newnodes[n]];need(set(nodes)-set(same)=={'record','main'},'all original allowlist, file reads, per-file framing, caps and helpers preserved')
 oa={n.targets[0].id:ast.literal_eval(n.value)for n in ast.parse(before).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ('CAP','CHUNK','ALLOWLIST')}
 na={n.targets[0].id:ast.literal_eval(n.value)for n in ast.parse(after).body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ('CAP','CHUNK','ALLOWLIST')}
 need(oa==na and oa['CAP']==8388608 and len(oa['ALLOWLIST'])==66,'exact original66 and decoded8MiB')
 put(D/'frozen/EMIT_RESULT_LOG.v1.py',raw);put(D/'prepared/EMIT_RESULT_LOG.v2.py',after.encode())
 relation=dict(schema='heptatorch.full65.future-lossless-log.complete-emitter-inverse.v2',before=pin(raw),after=pin(after.encode()),before_text=before,after_text=after,edits=edits,whole_inverse=True,original_complete_functions_unchanged=same,original_allowlist=oa['ALLOWLIST'],original_decoded_cap=8388608,original_CPU=30,original_wall=45,original_AS=268435456,original_nice=19,encoded_framing_cap_separate_from_decoded_cap=16777216,workflow_changed=False,manifest_changed=False,TRIGGER_changed=False,native_or_CI_reexecuted=False,future_emitter_main_executed=False)
 out=(json.dumps(relation,sort_keys=True,indent=2)+'\n').encode();put(D/'COMPLETE_EMITTER_V1_V2_INVERSE.json',out)
 print(json.dumps(dict(status='PASS_PREPARED_FUTURE_EMITTER_COMPLETE_INVERSE_ONLY',emitter=pin(after.encode()),relation=pin(out),unchanged_original_functions=same)),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
