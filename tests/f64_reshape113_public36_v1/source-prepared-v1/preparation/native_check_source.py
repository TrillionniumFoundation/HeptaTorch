#!/usr/bin/env python3
"""Check complete public36 sources without executing Torch or a native image."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,subprocess,sys
HERE=Path(__file__).resolve().parent
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def inverse(before,after,record):
 need(pin(before)==record['original']and pin(after)==record['derived'],'complete original and derived pins');value=before.decode()
 for row in record['changes']:
  need(value.count(row['before'])==row['count'],'entire forward occurrence count');value=value.replace(row['before'],row['after'])
 need(value.encode()==after,'complete forward file')
 for row in reversed(record['changes']):
  need(value.count(row['after'])==row['count'],'entire reverse occurrence count');value=value.replace(row['after'],row['before'])
 need(value.encode()==before,'complete original recovered')
def cases_check(cases,reference,contract):
 need(len(cases)==36 and len(reference)==24 and cases[:24]==reference,'complete exact24 positive rows and12 public refusals')
 need([row['index']for row in cases]==list(range(36)),'complete ordered case identifiers')
 need(sum(row['expected_snapshot_count']for row in reference)==160,'all160 positive snapshots')
 need(sum(bool(row['mutate'])for row in reference)==2,'exact four public fill operations')
 need([row['expected_status']for row in cases[24:]]==[7,7,7,1,2,2,2,7,7,2,100,7],'all original public error codes')
 need(cases[24:]==contract['cases']and contract['expected_empty_response_rows']is True,'entire original refusal definitions')
 need(contract['negative_native_snapshots']==19 and contract['atomic_unchanged14_checks']==9,'all live-state refusal checks')
 need(cases[-1]['operation']=='legacy_query2'and cases[27]['operation']=='stale','explicit old header and released public handle cases')
 need(contract['root_original35_and_Owner_open']and contract['tracked_F64_reshape_open'],'qualification boundaries retained')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);root=a.package
 D=module(root/'run.py','reshape113_complete_public36_source');lock=D.source();reference=json.loads((root/'reference-cases.json').read_bytes())['cases'];cases=json.loads((root/'cases.json').read_bytes())['cases'];contract=json.loads((root/'refusal-contract.json').read_bytes());cases_check(cases,reference,contract)
 expected=dict(bytes=13893,sha256='02cd3172034806aa79db8dc9b9645e43f9679dc497cf4968ff620b268b54379b');need(pin((root/'reference-cases.json').read_bytes())==expected,'entire fixed positive case bytes')
 inverses=[]
 for prefix,basis,derived in [('wire','basis-public_wire.py','public_wire.py'),('raw-replay','basis-raw_replay.py','raw_replay.py')]:
  record=json.loads((root/(prefix+'-inverse.json')).read_bytes());inverse((root/basis).read_bytes(),(root/derived).read_bytes(),record);inverses.append(dict(name=prefix,edits=len(record['changes']),original=record['original'],derived=record['derived']))
 need([row['edits']for row in inverses]==[1,3],'only one declared raw-copy domain extension and three raw-replay population labels')
 old=(root/'basis-observer-run.py').read_bytes();template=(root/'basis-native-driver-template.py').read_bytes();declarations=[]
 for name in('decode_response','Refusal','Session'):
  node=next(n for n in ast.parse(old).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name);declarations.append(ast.get_source_segment(old.decode(),node))
 need(template.count(b'__PUBLIC_SESSION_DECLARATIONS__')==1 and template.replace(b'__PUBLIC_SESSION_DECLARATIONS__','\n'.join(declarations).encode())==(root/'run.py').read_bytes(),'whole template and complete original public transport insertion')
 support=json.loads((root/'complete-refusal-and-reshape-functions.json').read_bytes());pins=json.loads((root/'source-function-pins.json').read_bytes());need(pins['source']==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')and set(support)==set(pins['files'])and len(support)==12,'whole current source and12 complete parser/reshape bodies')
 for name,text in support.items():need(pin(text.encode())==pins['files'][name]and text.startswith('fn '+name+'(')and text.endswith('end\n'),'complete current function '+name)
 for q in root.rglob('*.py'):ast.parse(q.read_bytes(),filename=str(q))
 controls=[]
 mutations=[('missing-positive',lambda c,r,k:c.pop(0)),('missing-refusal',lambda c,r,k:c.pop()),('positive-word',lambda c,r,k:c[0]['storage_words'].__setitem__(0,'0000000000000000')),('refusal-code',lambda c,r,k:c[24].__setitem__('expected_status',0)),('order',lambda c,r,k:c[0].__setitem__('index',1)),('missing-state-snapshot',lambda c,r,k:k.__setitem__('negative_native_snapshots',18)),('missing-atomic-check',lambda c,r,k:k.__setitem__('atomic_unchanged14_checks',8)),('legacy-header-contract',lambda c,r,k:c[-1].__setitem__('operation','new_header_query2')),('scope',lambda c,r,k:k.__setitem__('tracked_F64_reshape_open',False))]
 for name,change in mutations:
  c,r,k=copy.deepcopy(cases),copy.deepcopy(reference),copy.deepcopy(contract);change(c,r,k)
  try:cases_check(c,r,k)
  except ValueError:controls.append(dict(name=name,rejected=True))
  else:raise ValueError('source negative control accepted '+name)
 cli=[]
 for filename in('run.py','raw_replay.py'):
  command=[sys.executable,'-I','-S','-B',str(root/filename),'--help'];result=subprocess.run(command,capture_output=True,timeout=30);need(result.returncode==0 and not result.stderr,'complete real CLI '+filename);(a.output/(filename+'.stdout')).write_bytes(result.stdout);(a.output/(filename+'.stderr')).write_bytes(result.stderr);cli.append(dict(argv=command,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr)))
 binding=enc(dict(ready=False));(a.output/'pending-binding.json').write_bytes(binding);command=[sys.executable,'-I','-S','-B',str(root/'run.py')]
 for flag in('source-root','source-package','build-root','basis','admission-package'):command+=['--'+flag,str(a.output/'pending-unused')]
 command+=['--binding',str(a.output/'pending-binding.json'),'--binding-sha256',pin(binding)['sha256'],'--output',str(a.output/'pending-actual'),'--source-only'];refused=subprocess.run(command,capture_output=True,timeout=30);need(refused.returncode!=0 and b'entire actual3838 J binding required before native'in refused.stderr,'unready binding refuses before source/native access');(a.output/'pending.stdout').write_bytes(refused.stdout);(a.output/'pending.stderr').write_bytes(refused.stderr)
 D.source();report=dict(status='PASS_COMPLETE_PUBLIC36_SOURCE_ONLY',files=len(lock['files'])+1,cases=36,positive_cases=24,positive_snapshots=160,positive_fields=2240,refusals=12,negative_snapshots=19,fields_per_snapshot=14,complete_current_function_bodies=12,whole_inverses=inverses,negative_controls=controls,complete_cli=cli,pending_binding_refusal=dict(exit_code=refused.returncode,stdout=pin(refused.stdout),stderr=pin(refused.stderr)),source_manifest=pin((root/'source-lock.json').read_bytes()),actual_native_executed=False,Torch_executed=False,complete_J_pending=True,numerically_qualified=False,original84_reference_resampled=False,tracked_F64_reshape_qualified=False,original35_qualified=False)
 (a.output/'report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
