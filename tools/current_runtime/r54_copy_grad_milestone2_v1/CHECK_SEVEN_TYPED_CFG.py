import json,resource,signal
from pathlib import Path
import TYPED_CFG_VALIDATOR_V2 as H
from CHECK_LOW_F32_PATH import functions,HERE,enc,pin,PATCHES
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(20)
raw,fs=functions();new=('rankn_cast_ad_view_backward_r46_v1','normalization_cast_capture_r46_v1')
for n in new:fs[n]=(HERE/'high-view-capture-candidate-v1'/f'{n}.hepta').read_text()
fs['retainedlayout_leaf_valid']=(HERE/'low-bound-leaf-candidate-v1/retainedlayout_leaf_valid.hepta').read_text()
fs['gradient_get_public']=(HERE/'copy-gradient-query-candidate-v1/gradient_get_public.hepta').read_text()
new=new+('gradient_get_public',)
sigs={n:H.signature(t)for n,t in fs.items()};r={}
for n in tuple(PATCHES)+new:r[n]={'pin':pin(fs[n].encode()),'typed_cfg':H.validate(H.parse(fs[n]),sigs)}
fixtures=[]
for op in ('int.add.checked','int.sub.checked','int.mul.checked'):
 f=f'fn checked(a:u64,b:u64) -> (u64) effects(trap) entry(start)\nblock start(a:u64,b:u64)\n  result:u64 = {op}(a,b)\n  ret(result)\nend\n'
 fixtures.append({'op':op,'positive':H.validate(H.parse(f),{}),'negative':[]})
 for bad in [f.replace('result:u64','result:bool'),f.replace('(a,b)','(a)'),f.replace('b:u64','b:u8'),f.replace('ret(result)','ret(missing)')]:
  try:H.validate(H.parse(bad),{})
  except (ValueError,KeyError) as e:fixtures[-1]['negative'].append({'whole_utf8':bad,'type':type(e).__name__,'message':str(e)})
  else:raise AssertionError('malformed checked operation accepted')
boolean_fixtures=[]
for value in (True,False):
    text='fn boolean() -> (bool) effects() entry(start)\nblock start()\n  result:bool = const() '+json.dumps({'value':value},separators=(',',':'))+'\n  ret(result)\nend\n'
    boolean_fixtures.append({'whole_utf8':text,'positive':H.validate(H.parse(text),{})})
for dtype,value in [('bool',1),('bool',0),('u64',True),('u64',False),('u8',256),('u64',-1)]:
    text=f'fn boolean() -> ({dtype}) effects() entry(start)\nblock start()\n  result:{dtype} = const() '+json.dumps({'value':value},separators=(',',':'))+'\n  ret(result)\nend\n'
    try:H.validate(H.parse(text),{})
    except ValueError as e:boolean_fixtures.append({'whole_utf8':text,'refusal':str(e)})
    else:raise AssertionError('malformed constant accepted')
with (HERE/'SEVEN_FUNCTION_TYPED_CFG.json').open('xb')as f:f.write(enc({'status':'PASS_ALL_SEVEN_COMPLETE_FUNCTION_TYPED_CFG','all4470_signatures':len(sigs),'functions':r,'checked_integer_fixtures':fixtures,'boolean_fixtures':boolean_fixtures,'validator':pin((HERE/'TYPED_CFG_VALIDATOR_V2.py').read_bytes()),'native_executed':False}))
print(json.dumps({'functions':len(r),'positive_fixtures':3,'negative_fixtures':12,'status':'PASS'},sort_keys=True))
