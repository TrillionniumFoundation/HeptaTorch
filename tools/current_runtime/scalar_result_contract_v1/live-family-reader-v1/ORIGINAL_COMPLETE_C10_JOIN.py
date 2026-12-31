import collections,re
from common import need
def actual_scalar_type(q):
 k=q['tag']
 if k in (0,5):return 7
 if k in (1,6):return 4
 if k==2:return 4 if q['low']<1<<63 else 29
 if k==3:return 10
 if k in (4,7):return 11
 raise ValueError('valid fixed Scalar constructor class')
def effective_scalar_type(actual,default):
 if actual==7:return default
 if actual==10:return 8 if default==5 else 10 if default==7 else 9
 return actual
def original_complete_C10_join(n,cases,oracle,cpp,enum):
 block=enum.split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')[1].split('\n\n')[0];names={int(i):name for name,i in re.findall(r', ([A-Za-z0-9_]+)\) /\* ([0-9]+) \*/',block)};need(set(names)==set(range(47)),'whole source-owned enum declaration');names[47]='Undefined'
 assert_lines={axis:next(i for i,line in enumerate(cpp.splitlines(),1) if 'TORCH_INTERNAL_ASSERT(ix_'+axis+' != -1)' in line) for axis in ('a','b')}
 join=[];counts=collections.Counter()
 for i,(case,ref,actual) in enumerate(zip(cases['rows'],oracle['rows'],n['matrix'])):
  need(case['id']==ref['id']==actual['id']==i and actual['before_default']==actual['after_default']==ref['default']==case['default'],'whole case identity and actual default state')
  x,y=case['a'],case['b'];need(actual['commands']==[[61102,1,x['tag'],x['low'],x['high'],y['tag'],y['low'],y['high']]],'exact frozen eight-word actual Scalar request');need(ref['actual_a_type']==actual_scalar_type(x) and ref['actual_b_type']==actual_scalar_type(y),'actual C10 constructor branches and all symbolic type tags')
  got=actual['records'][0];expected_error='';code=None
  if ref['result']>=0:need(actual['status']==0 and got['error']==0 and got['value']==ref['result'] and not ref['error'] and not ref['error_type'],'entire actual native result equals actual ATen result');counts['success']+=1
  else:
   need(actual['status']==got['error']==7 and ref['error_type']=='c10::Error' and got['value']>>16==case['default'],'actual native/C10 error class and exact default context');code=got['value']&65535;a_type=effective_scalar_type(ref['actual_a_type'],case['default']);b_type=effective_scalar_type(ref['actual_b_type'],case['default']);a_name,b_name=names[a_type],names[b_type]
   if code==258:expected_error='promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: '+a_name+' '+b_name
   elif code==259:expected_error='Promotion for Float8 Types is not supported, attempted to promote '+a_name+' and '+b_name
   elif code==260:expected_error='Promotion for uint16, uint32, uint64 types is not supported, attempted to promote '+a_name+' and '+b_name
   elif code in (261,262):
    axis='a' if code==261 else 'b';expected_error='ix_'+axis+' != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType.cpp":'+str(assert_lines[axis])+', please report a bug to PyTorch. '
   else:raise ValueError('unexpected complete actual Scalar diagnostic')
   need(ref['error']==expected_error,'whole exact source-defined C10 exception including operand order, source line and suffix');counts[str(code)]+=1
  need(ref['default_after']==case['default'] and ref['complex_default_after']==(8 if case['default']==5 else 10 if case['default']==7 else 9) and ref['symbolic_value_evaluations']==0,'actual whole C10 state and zero symbolic value evaluation')
  join.append({'id':i,'family':case['family'],'native_frame':actual['frame'],'actual_ATen_result':ref['result'],'native_record':got,'actual_C10_error_type':ref['error_type'],'actual_C10_error_full_text':ref['error'],'source_defined_diagnostic_code':code,'whole_equal':True})
 need(dict(counts)=={'success':5628,'260':1298,'258':140,'259':140,'261':96,'262':96},'complete success and full exception population')
 return join,dict(counts)
