#!/usr/bin/env python3
"""Independently parse all new fixed-C++ failed-default records; never run Torch."""
import hashlib,json,re
SPEC_PIN={"bytes":8589,"sha256":"e73aa3d19cb8f3e40976b921a3c30a342bc4ce97ac47efbd668a0957fad38348"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def definitions(spec_raw,source_raw):
 need(pin(spec_raw)==SPEC_PIN,'entire fixed new observation specification');spec=json.loads(spec_raw)
 need(pin(source_raw)=={k:spec['files']['SOURCE_INPUTS.json'][k]for k in ('bytes','sha256')},'all thirteen complete source definitions')
 sources=json.loads(source_raw);need(set(sources)==set(spec['source_definitions']) and len(sources)==13,'complete direct source population')
 for name,source in sources.items():need(pin(source.encode())=={k:spec['source_definitions'][name][k]for k in ('bytes','sha256')},'whole source '+name)
 macro=sources['ScalarTypeEnum.h'].split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_) \\\n',1)[1].split('\n\n',1)[0]
 names=[]
 for line in macro.splitlines():
  m=re.fullmatch(r'\s*_\(.+,\s*(\w+)\)\s*/\*\s*(\d+)\s*\*/\s*\\?',line);need(m is not None,'whole indexed enum row')
  need(int(m[2])==len(names),'complete ordered ScalarType enum');names.append(m[1])
 need(len(names)==47,'all fixed ScalarType declarations');names.append('Undefined');code={n:i for i,n in enumerate(names)}
 need('default_dtype = dtype;\n  default_dtype_as_scalartype = default_dtype.toScalarType();'in sources['DefaultDtype.cpp'],'entire source order binding')
 need('"Unsupported TypeMeta in ATen: "'in sources['typeid.cpp'] and '" (please report this error)"'in sources['typeid.cpp'],'exact unsupported TypeMeta source messages')
 need('"Promotion for uint16, uint32, uint64 types is not supported, attempted to promote "'in sources['ScalarType.cpp'],'exact original promotion error clause')
 return spec,sources,names,code
def parse_complete(stdout,stderr,spec_raw,source_raw):
 need(stderr==b'','complete actual observer stderr empty')
 spec,sources,names,code=definitions(spec_raw,source_raw)
 text=stdout.decode('ascii');need(text.endswith('\n'),'complete final LF');lines=text.splitlines()
 need(len(lines)==3986 and len(lines)==1+48*(2+81)+1,'complete new native output population')
 h=lines[0].split('\t');need(len(h)==9 and h[:4]==['HEADER','TYPEMETA_DEFAULT_FAILURE_V1','48','2'],'actual ABI/type count header')
 bad=int(h[4]);need(48<=bad<=65535 and h[5]=='0','valid registered non-scalar projected index')
 need(list(map(int,h[6:]))==[code['Float'],code['Float'],code['ComplexFloat']],'initial live globals')
 def complex_default(i):return code['ComplexHalf']if i==code['Half']else code['ComplexDouble']if i==code['Double']else code['ComplexFloat']
 expected_types=[code[n]for n in ['Double','Long','Long','UInt64','ComplexDouble','Bool','Double','Long','Bool']]
 cursor=1;rows=[];setters=[];errors={'unsupported_typemeta':0,'bare_unsigned_promotion':0};successes=0
 def error_string(raw):
  need(len(raw)%2==0 and re.fullmatch('[0-9a-f]*',raw)is not None,'entire canonical exception bytes')
  return bytes.fromhex(raw).decode('utf-8')
 for old in range(48):
  cx=complex_default(old);pre=lines[cursor].split('\t');cursor+=1
  need(pre==['BEFORE',str(old),str(old),str(old),str(cx)],'actual prior valid default and both caches')
  line=lines[cursor];fields=line.split('\t');cursor+=1
  need(len(fields)==9 and fields[:7]==['SET',str(old),str(bad),str(bad),str(old),str(cx),'1'],'failed setter commits exactly new TypeMeta with old caches')
  setter_error=error_string(fields[8]);need(fields[7]=='c10::Error' and setter_error.startswith('Unsupported TypeMeta in ATen: ')and setter_error.endswith(' (please report this error)'),'complete native unsupported TypeMeta exception')
  setters.append(dict(old_dtype=old,incoming_index=bad,actual_after=[bad,old,cx],error_type=fields[7],error=setter_error,raw_line=line))
  for ai in range(9):
   for bi in range(9):
    identifier=old*81+ai*9+bi;line=lines[cursor];fields=line.split('\t');cursor+=1
    need(len(fields)==17 and fields[:5]==['Q',str(identifier),str(old),str(ai),str(bi)],'complete ordered actual pair identity')
    at,bt=map(int,fields[5:7]);need([at,bt]==[expected_types[ai],expected_types[bi]],'actual Scalar tag-only type and uint64 normalization')
    need(list(map(int,fields[7:10]))==list(map(int,fields[11:14]))==[bad,old,cx],'same real default and both caches before/after each call')
    need(fields[14]=='0','no symbolic value evaluation')
    actual=int(fields[10]);error=error_string(fields[16]);kind=fields[15]
    if ai in (0,6)or bi in (0,6):
     need(actual==-1 and kind=='c10::Error' and error==setter_error,'floating access reaches exactly same unsupported default TypeMeta')
     family='unsupported_typemeta';errors[family]+=1;expected=None
    elif (ai==3)!=(bi==3):
     na=cx if ai==4 else at;nb=cx if bi==4 else bt
     expected_error='Promotion for uint16, uint32, uint64 types is not supported, attempted to promote '+names[na]+' and '+names[nb]
     need(actual==-1 and kind=='c10::Error' and error==expected_error,'all full original UInt64 promotion error messages')
     family='bare_unsigned_promotion';errors[family]+=1;expected=None
    else:
     expected=code['UInt64']if ai==bi==3 else cx if ai==4 or bi==4 else code['Long']if ai in (1,2,7)or bi in (1,2,7)else code['Bool']
     need(actual==expected and not kind and not error,'complete non-floating original promotion subset')
     family='success';successes+=1
    rows.append(dict(id=identifier,old_dtype=old,a_class=ai,b_class=bi,actual_a_type=at,actual_b_type=bt,actual_before=[bad,old,cx],actual_result=actual,actual_after=[bad,old,cx],symbolic_value_evaluations=0,error_family=family,error_type=kind,error=error,source_expected=expected,raw_line=line))
 need(cursor==len(lines)-1 and lines[cursor]=='EOF\t48\t3888\t0\t6\t6\t9','complete native EOF and actual reset')
 need(len(rows)==3888 and len(setters)==48 and errors==dict(unsupported_typemeta=1536,bare_unsigned_promotion=576)and successes==1776,'complete source-defined populations')
 return dict(schema='heptatorch.typemeta-failed-default.complete-independent-observations.v1',status='PASS_COMPLETE_NEW_REGISTERED_TYPEMETA_OBSERVATION_ONLY',stdout=pin(stdout),stderr=pin(stderr),actual_non_scalar_index=bad,setters=setters,rows=rows,complete_setters=48,complete_post_failure_pairs=3888,errors=errors,successes=successes,all_full_native_exceptions_retained=True,symbolic_value_evaluations=0,all_before_after_globals_bound=True,old7398_rows_reexecuted=False,arbitrary_registered_types_exhausted=False,arbitrary_payload_values_exhausted=False,native_HIA_executed=False,whole_frontend_qualification=False)
def actual_mutation_controls(stdout,stderr,spec_raw,source_raw):
 lines=stdout.decode('ascii').splitlines(keepends=True);rows=[]
 def attempt(name,index,column,replacement):
  before=lines[index];parts=before.rstrip('\n').split('\t');parts[column]=replacement;after='\t'.join(parts)+'\n'
  need(after!=before,'real nonidentity native line mutation');changed=lines[:];changed[index]=after;raw=''.join(changed).encode()
  try:parse_complete(raw,stderr,spec_raw,source_raw)
  except AssertionError as e:reason=str(e)
  else:raise AssertionError('actual complete native mutation admitted '+name)
  rows.append(dict(name=name,source=pin(stdout),mutated=pin(raw),line=index,before_utf8=before,after_utf8=after,rejection=reason,full_inverse_equal=''.join(changed[:index]+[before]+changed[index+1:]).encode()==stdout))
 bad=lines[0].split('\t')[4]
 for name,index,column,value in [
  ('wrong_registered_type_kind',0,5,'1'),('wrong_typemeta_size',0,3,'8'),
  ('failed_setter_rolls_back_index',2,3,'0'),('failed_setter_erases_scalar_cache',2,4,'47'),
  ('failed_setter_erases_complex_cache',2,5,'8'),('missing_native_setter_error',2,7,''),
  ('wrong_native_scalar_type',3,5,'4'),('wrong_live_default_before_call',3,7,'0'),
  ('wrong_live_default_after_call',3,11,'0'),('symbolic_value_evaluated',3,14,'1'),
  ('native_exception_bytes_changed',3,16,'00'),('wrong_complete_pair_identity',4,1,'0'),
  ('wrong_reset_default',len(lines)-1,4,bad)]:
  attempt(name,index,column,value)
 need(len(rows)==13 and all(r['full_inverse_equal']for r in rows),'all thirteen full real-output refusal relations')
 return dict(status='PASS13_ACTUAL_COMPLETE_OUTPUT_MUTATIONS_REJECTED',controls=rows,count=13)
