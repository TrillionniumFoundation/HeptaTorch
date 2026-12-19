#!/usr/bin/env python3
"""Check the actual Adam option ABI and corrected serializer without Torch/native execution."""
import argparse,ast,hashlib,json,re,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OPTIONS=('lr','beta1','beta2','eps','weight_decay','amsgrad','maximize')
LITERAL_F32={0.0:0,0.0625:0x3d800000,0.125:0x3e000000,0.25:0x3e800000,0.5:0x3f000000,0.75:0x3f400000}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'single-link complete source')
 raw=path.read_bytes();after=path.lstat()
 need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'whole source remains physically stable');return raw
def function(raw,name):
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(nodes)==1,'one whole actual serializer function')
 scope=dict(struct=struct,OPTIONS=OPTIONS)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'<whole-serializer-function>','exec'),scope)
 return scope[name]
def check():
 raw_index=read(HERE/'source-index.json');index=json.loads(raw_index)
 need(index['schema']=='heptatorch.adam3695.option-carrier-source.v2','corrected distinct source identity')
 need({p.name for p in HERE.iterdir()}==set(index['files'])|{'source-index.json'},'complete closed carrier-proof package')
 inputs={}
 for name,want in index['files'].items():
  need(Path(name).name==name,'flat source name')
  raw=read(HERE/name);need(pin(raw)==want,'complete source pin '+name);inputs[name]=raw
  if name.endswith('.py'):ast.parse(raw,filename=name)
 inverse=json.loads(inputs['carrier-inverse.json']);current=inputs['prepared-v1-driver.py'].decode()
 need(pin(current.encode())==inverse['original'] and pin(inputs['driver.py'])==inverse['derived'],'entire frozen failed-preparation and corrected driver')
 for edit in inverse['changes']:
  need(current.count(edit['before'])==edit['count'],'complete exact forward span');current=current.replace(edit['before'],edit['after'])
 need(current.encode()==inputs['driver.py'],'entire corrected driver reproduced')
 for edit in reversed(inverse['changes']):
  need(current.count(edit['after'])==edit['count'],'complete exact reverse span');current=current.replace(edit['after'],edit['before'])
 need(current.encode()==inputs['prepared-v1-driver.py'],'entire prepared-v1 driver inverse')
 need(len(inverse['changes'])==1 and inverse['changes'][0]['count']==1,'only option representation changed')
 partition=json.loads(inputs['actual-common3692-partition.json'])
 unit=inputs['actual-common3692-unit24.hepta']
 row=[x for x in partition['partition_capacity']['source_units'] if x['name']=='combinedcore3692rank_24']
 need(len(row)==1 and {k:row[0][k] for k in ('bytes','sha256')}==pin(unit)
      and partition['source_sha256']=='24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3',
      'whole actual repartitioned unit bound to whole current3692 parent')
 for name in ('owned_adam_word','owned_adam_defaults','owned_adam_group_inventory','owned_adam_state_inventory'):
  found=re.findall(rb'^fn '+name.encode()+rb'\([\s\S]*?^end\n',unit,re.M)
  need(len(found)==1 and found[0]==inputs[name+'.hepta'],'each complete production ABI function equals actual unit')
 need(b'{"value":4294967295}' in inputs['owned_adam_word.hepta'] and b'{"value":1065353216}' in inputs['owned_adam_defaults.hepta'],'actual original uint32 bound and F32 one')
 cfg='cfg=[W.bits(x) for x in (o["lr"],*o["betas"],o["eps"],o["weight_decay"])]'
 flags='cfg += [int(o["amsgrad"]),int(o["maximize"]),0]'
 for name in ('original16-native.py','original68-native.py'):
  text=inputs[name].decode();need(text.count(cfg)==1 and text.count(flags)==1,'both original84 public serializers preserve five F32 words and flag order')
 need(pin(inputs['original-protocol.py'])==dict(bytes=4229,sha256='5b99b0e508c2093fe830e509fffbb46b709f65e85b669ab6d79a32d425aa95ac'),'entire original84 public protocol')
 old_bits=function(inputs['original-protocol.py'],'bits')
 corrected=function(inputs['driver.py'],'option_words');prepared=function(inputs['prepared-v1-driver.py'],'option_words')
 plan=json.loads(inputs['cases.json'])
 need(pin(inputs['cases.json'])==dict(bytes=50144,sha256='df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55'),'original new16 mathematical matrix unchanged')
 need(plan['expected_case_count']==len(plan['cases'])==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3104,'entire fixed finite matrix')
 need(plan['comparison']==dict(policy='exact_complete_finite_words_and_all_public_metadata',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True) and len(plan['original_tensor_fields'])==14 and len(plan['public_tensor_fields'])==12,'zero tolerance and full original tensor fields')
 rows=[]
 for case in plan['cases']:
  groups=list(case['initial_groups'])+[g for cycle in case['cycles'] for g in cycle.get('add_groups',[])]
  options=[case['defaults']]+[dict(case['defaults'],**g['overrides']) for g in groups]
  for ordinal,values in enumerate(options):
   wanted=[]
   for key in OPTIONS[:5]:
    value=values[key];need(value in LITERAL_F32 and struct.unpack('<f',struct.pack('<f',value))[0]==value,'original dyadic hyperparameter exactly representable')
    word=LITERAL_F32[value];need(old_bits(value)==word,'whole original84 bits function agrees with independent literal');wanted.append(word)
   wanted.extend([int(values['amsgrad']),int(values['maximize']),0])
   actual=dict(values);actual['betas']=(actual.pop('beta1'),actual.pop('beta2'))
   words=corrected(actual);old=prepared(actual)
   need(words==[f'{word:016x}' for word in wanted] and len(words)==8,'all five F32 words and original flags exact in u64 carriers')
   need(all(0<=int(word,16)<=0xffffffff for word in words[:5]) and [int(word,16) for word in words[5:]]==[int(values['amsgrad']),int(values['maximize']),0],'actual uint32 bound and original flag order')
   need(old!=words and any(int(word,16)>0xffffffff for word in old[:5]),'frozen prepared-v1 F64 carrier defect actually rejected')
   rows.append(dict(case=case['name'],option_ordinal=ordinal,corrected_words=words,prepared_v1_words=old,prepared_v1_rejected=True))
 need(len(rows)==64,'all defaults and initial/added-group option sets')
 for name,raw in inputs.items():need(read(HERE/name)==raw,'all complete carrier inputs unchanged')
 need(read(HERE/'source-index.json')==raw_index,'whole carrier index unchanged')
 return dict(schema='heptatorch.adam3695.actual-carrier-source-validation.v2',status='PASS_OPTION_CARRIER_SOURCE_ONLY',source_index=pin(raw_index),inputs={n:pin(r) for n,r in inputs.items()},actual_parent_unit=pin(unit),option_sets=64,checked_f32_words=320,prepared_v1_rejected_sets=64,whole_prepared_v1_inverse=True,case_source=pin(inputs['cases.json']),cases=16,cycles=128,planned_snapshots=3104,rows=rows,old84_recollected=False,zero_tolerance_preserved=True,all_inputs_unchanged=True,Torch_executed=False,native_executed=False,numerically_qualified=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original source gate')
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 result=check()
 with args.output.open('x') as stream:stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps({k:result[k] for k in ('status','option_sets','checked_f32_words','prepared_v1_rejected_sets','cases','planned_snapshots')}),flush=True)
if __name__=='__main__':main()
