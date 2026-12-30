from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent
def pin(b):
 b=b.encode()if isinstance(b,str)else b
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def derive(src,dst,edits,inv):
 before=(H/src).read_text();s=before;rows=[]
 for a,b in edits:
  assert s.count(a)==1;aindex=s.index(a);after=s[:aindex]+b+s[aindex+len(a):]
  rows.append({'offset':aindex,'before':a,'after':b,'input':pin(s),'output':pin(after)});s=after
 with (H/dst).open('x')as f:f.write(s)
 with (H/inv).open('x')as f:json.dump({'before':{**pin(before),'whole_utf8':before},'after':{**pin(s),'whole_utf8':s},'steps':rows},f,sort_keys=True,indent=2);f.write('\n')
a='need(type(value) is int and dtype.startswith("u") and 0 <= value < (1 << (64 if dtype == "usize" else int(dtype[1:]))), "constant range")'
b='need((dtype == "bool" and type(value) is bool) or (type(value) is int and dtype.startswith("u") and 0 <= value < (1 << (64 if dtype == "usize" else int(dtype[1:])))), "constant range")'
derive('TYPED_CFG_VALIDATOR.py','TYPED_CFG_VALIDATOR_V2.py',[(a,b)],'TYPED_CFG_BOOL_V2_INVERSE.json')
a='with (HERE/\'SIX_FUNCTION_TYPED_CFG.json\').open(\'xb\')as f:'
b='''boolean_fixtures=[]
for value in (True,False):
    text='fn boolean() -> (bool) effects() entry(start)\\nblock start()\\n  result:bool = const() '+json.dumps({'value':value},separators=(',',':'))+'\\n  ret(result)\\nend\\n'
    boolean_fixtures.append({'whole_utf8':text,'positive':H.validate(H.parse(text),{})})
for dtype,value in [('bool',1),('bool',0),('u64',True),('u64',False),('u8',256),('u64',-1)]:
    text=f'fn boolean() -> ({dtype}) effects() entry(start)\\nblock start()\\n  result:{dtype} = const() '+json.dumps({'value':value},separators=(',',':'))+'\\n  ret(result)\\nend\\n'
    try:H.validate(H.parse(text),{})
    except ValueError as e:boolean_fixtures.append({'whole_utf8':text,'refusal':str(e)})
    else:raise AssertionError('malformed constant accepted')
with (HERE/'SIX_FUNCTION_TYPED_CFG_V2.json').open('xb')as f:'''
derive('CHECK_SIX_TYPED_CFG.py','CHECK_SIX_TYPED_CFG.v2.py',[
 ('import TYPED_CFG_VALIDATOR as H','import TYPED_CFG_VALIDATOR_V2 as H'),(a,b),
 ("'checked_integer_fixtures':fixtures,","'checked_integer_fixtures':fixtures,'boolean_fixtures':boolean_fixtures,"),
 ("HERE/'TYPED_CFG_VALIDATOR.py'","HERE/'TYPED_CFG_VALIDATOR_V2.py'")], 'CHECK_SIX_TYPED_CFG_V2_INVERSE.json')
