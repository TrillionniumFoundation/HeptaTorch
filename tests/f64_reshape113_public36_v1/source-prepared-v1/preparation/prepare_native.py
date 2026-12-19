#!/usr/bin/env python3
"""Freeze the complete ordinary24-positive/12-refusal observer, without execution."""
from pathlib import Path
import argparse,ast,hashlib,json,os,re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(before,edits):
 s=before.decode();rows=[]
 for a,b in edits:
  n=s.count(a);need(n>0,'present complete edit');s=s.replace(a,b);rows.append(dict(before=a,after=b,count=n))
 after=s.encode()
 for e in reversed(rows):need(s.count(e['after'])==e['count'],'complete reverse counts');s=s.replace(e['after'],e['before'])
 need(s.encode()==before,'entire original recovered');return after,dict(original=pin(before),derived=pin(after),changes=rows)
def main():
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 basis=ROOT/'joint3837-native84-stage-v1/package';wire=(basis/'observer/public_wire.py').read_bytes();observer=(basis/'observer/run.py').read_bytes();need(pin(observer)==dict(bytes=20305,sha256='865308357ef65245b7e550dbf655b7e55b1ef26845b8619635890c8a7de1099b'),'entire fixed original observer')
 old="        need(all(math.isfinite(x) for x in struct.unpack('<'+('f' if dtype==0 else 'd')*count,data['payload'])),'finite actual native tensor')"
 new="        need(dtype==4,'actual F64 tensor in the declared complete raw-copy domain; nonfinite words are never normalized')"
 updated,inv=derive(wire,[(old,new)]);files={'basis-public_wire.py':wire,'public_wire.py':updated,'wire-inverse.json':enc(inv),'basis-observer-run.py':observer}
 declarations=[]
 for name in('decode_response','Refusal','Session'):
  node=next(n for n in ast.parse(observer).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name);declarations.append(ast.get_source_segment(observer.decode(),node))
 template=(HERE/'native_driver.py').read_bytes();need(template.count(b'__PUBLIC_SESSION_DECLARATIONS__')==1,'one exact public transport insertion');files['run.py']=template.replace(b'__PUBLIC_SESSION_DECLARATIONS__',('\n'.join(declarations)).encode())
 files['basis-native-driver-template.py']=template
 files['source_binding.py']=(ROOT/'joint3838-public84-preparation-v1/source_binding.py').read_bytes()
 pos=(HERE/'new-cases/cases.json').read_bytes();cases=json.loads(pos)['cases'];files['reference-cases.json']=pos
 definitions=[('tracked_F64_preserved_refusal','ordinary',7,4,True,[1]),('F16_preserved_refusal','ordinary',7,5,False,[1]),('BF16_preserved_refusal','ordinary',7,6,False,[1]),('released_public_handle','stale',1,4,False,[1]),('shape_numel_mismatch','ordinary',2,4,False,[2]),('two_inferred_dimensions','ordinary',2,4,False,[-1,-1]),('ambiguous_empty_inference','empty_ambiguous',2,4,False,[0,-1]),('nonzero_reserved_word','reserved',7,4,False,[1]),('wrong_declared_shape_payload_size','declared_size',7,4,False,[1]),('rank_above_original_four','rank5',2,4,False,[1]),('incomplete_shape_payload','incomplete',100,4,False,[1]),('old_protocol_query2_refusal','legacy_query2',7,4,False,[1])]
 negative=[]
 for name,op,status,dtype,req,target in definitions:
  negative.append(dict(index=24+len(negative),name=name,negative=True,operation=op,expected_status=status,dtype=dtype,requires_grad=req,target=target))
 files['cases.json']=enc(dict(schema='heptatorch.f64.reshape113.public36.cases.v1',cases=cases+negative))
 files['refusal-contract.json']=enc(dict(schema='heptatorch.f64.reshape113.original-error-contract.v1',cases=negative,expected_empty_response_rows=True,atomic_unchanged14_checks=9,negative_native_snapshots=19,source_anchors=dict(dtype_and_requires_refusal='to_command: f64_untracked_reshape and original_dtype_gate, original terror7 retained',stale='rankn_previous_public_node: all dead or unpublished handle branches terror1',shape_mismatch_and_inference='shape_infer_dimensions: original terror2 branches',reserved_and_declared_size='scalar_previous_to_command: command word3 must40, words4..7 zero, original terror7',rank5='scalar_previous_to_command: b26/b28 original rank<=4 or terror2',incomplete_payload='scalar_previous_to_command: b18/b19/b22 bounds for complete40-byte payload or terror100',legacy_query2='old HTORCH03 typed command retains only query0/1, terror7 otherwise; explicit new magic is absent'),root_original35_and_Owner_open=True,tracked_F64_reshape_open=True))
 raw=(ROOT/'joint3838-primary-source-v1/actual-v2/joint3838/aggregate.hepta').read_bytes();need(pin(raw)==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec'),'actual complete current source')
 bodies={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M)}
 names=['to_command','scalar_previous_to_command','rankn_previous_public_node','shape_infer_dimensions','shape_transform','shape_alias','shape_clone_contiguous','shape_compute_strides','shape_command_finish','public_node','to_view_public','view_previous_typed_command']
 files['complete-refusal-and-reshape-functions.json']=enc({n:bodies[n]for n in names});files['source-function-pins.json']=enc(dict(source=pin(raw),files={n:pin(bodies[n].encode())for n in names}))
 replay=(basis/'comparison/raw_replay.py').read_bytes();newreplay,d=derive(replay,[('==84,\'all original84 cases\'','==36,\'all original36 declared public reshape cases\''),('cases=84,frames=','cases=36,frames='),('PASS_COMPLETE_RAW_PUBLIC_AD_DIAGNOSTIC_REPLAY','PASS_COMPLETE_RAW_PUBLIC_RESHAPE36_REPLAY')]);files['raw_replay.py']=newreplay;files['basis-raw_replay.py']=replay;files['raw-replay-inverse.json']=enc(d)
 files['README.md']=b'# Ordinary F64 reshape public36 observer\n\nTwenty-four valid cases match an independent fixed Torch reference with160 complete14 snapshots. Twelve ordinary public refusal cases keep exact original error codes and check unchanged tensor state where a live F64 tensor remains. All inputs are public handles and fully initialized literal Storage. No raw address, private-memory observation, or host-process memory access is available.\n\nThe complete original wire is preserved by one explicit nonfinite raw-copy domain extension; response parsing, deadlines, PID/image identity, EOF and complete raw frames remain unchanged. Three complete refusal-aware transport functions are preserved byte-for-byte. All generated requests and responses are replayed with the original reader, changed only for the new36 population and status name.\n\nExecution requires a separately frozen complete actual3838 J binding before and after the matrix; both whole reports must match. The source and both complete parent projections are independently rechecked. No original84 reference is recollected. Tracked F64 reshape and original35/Owner qualification remain open.\n'
 for n,b in files.items():
  if n.endswith('.py'):ast.parse(b,filename=n)
 files['source-lock.json']=enc(dict(schema='heptatorch.f64.reshape113.public36.source.v1',files=[dict(path=n,**pin(b))for n,b in sorted(files.items())]))
 for name,b in files.items():
  q=a.output/name
  with q.open('xb')as f:f.write(b)
  q.chmod(0o644);need(q.read_bytes()==b,'whole native observer source readback')
 print(json.dumps(dict(status='PREPARED_PUBLIC36_SOURCE_ONLY',files=len(files),cases=36,positive=24,refusals=12,positive_snapshots=160,negative_snapshots=19,source_lock=pin(files['source-lock.json'])),sort_keys=True))
if __name__=='__main__':main()
