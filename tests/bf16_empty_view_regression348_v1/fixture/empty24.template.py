#!/usr/bin/env python3
"""Complete 348-case empty-view gate, with a separate 24-case integration debug subset.

No reference execution is available here. The two immutable reference reports
are inputs, and the original protocol and full Owner predicates are retained.
"""
import argparse,ast,gzip,hashlib,importlib.util,itertools,json,math,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE_SHA256='1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7'
INPUTS={
 'special4_original.py':(25949,'b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562'),
 'source/owner_client.py':(9780,'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'),
 'source/protocol.py':(4215,'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'),
 'source/owner_memory.py':(6156,'59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547'),
 'references/reference228.json':(1376346,'021f97ed26243a0af2bf11f58c80c6934ea265df2bdcfe7f19f61ff0c22cdf4f'),
 'references/reference120.json':(2720361,'a3f65a62a1c13db1ab55b349e93128d5a2c523a3c020f81bb0ee08ac8eda3a97')}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(path,name):
 before=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 need(path.read_bytes()==before,'whole imported source unchanged');return module
def canonical(shape):
 strides=[];extent=1
 for size in reversed(shape):strides.insert(0,extent);extent*=max(size,1)
 return strides
def words_hex(words):return struct.pack('<'+'H'*len(words),*words).hex()
def physical_words(words,shape,strides,offset,storage):
 need(len(words)==math.prod(shape),'complete logical word count')
 result=[None]*storage;seen=set()
 for coordinates,word in zip(itertools.product(*(range(n)for n in shape)),words):
  at=offset+sum(x*s for x,s in zip(coordinates,strides))
  need(type(word)is int and 0<=word<=65535 and 0<=at<storage and at not in seen,'all exact physical addresses')
  seen.add(at);result[at]=word
 need(len(seen)==storage,'dense gradient has no unobserved physical byte')
 return result
def raw_geometry(dtype,shape,strides,offset,storage):
 words=[dtype,len(shape),offset,storage,*shape,*strides]
 return struct.pack('<'+'Q'*len(words),*words)
def input_records():
 records={}
 for name,(size,sha)in INPUTS.items():
  path=HERE/name;need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),'regular canonical fixed input')
  before=path.stat();raw=path.read_bytes();after=path.stat()
  fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
  need(all(getattr(before,k)==getattr(after,k)for k in fields),'whole stable input')
  need(len(raw)==size and hashlib.sha256(raw).hexdigest()==sha,'entire fixed original input '+name)
  records[name]=dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical={k:getattr(before,k)for k in fields})
 return records
def plan(scope):
 need(scope in('debug24','full348'),'explicit finite population')
 result=[];counts={228:0,120:0}
 for population in (228,120):
  report=json.loads((HERE/'references'/('reference%d.json'%population)).read_bytes())
  expected_status='PASS_FIXED_TORCH_BF16_EMPTY_'+('VIEW'if population==228 else'NOD')+'_BOUNDARY_DIAGNOSTICS_ONLY'
  need(report['status']==expected_status and report['cases_count']==len(report['cases'])==population,'complete original reference population')
  need(report['reference']['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and report['reference']['cpu_capability']=='AVX2','fixed actual reference')
  for index,row in enumerate(report['cases']):
   layout=row['layout'];shape=layout['shape'];strides=layout['stride'];empty=row['empty_layout']
   if scope=='debug24'and row['pattern']!='mixed':continue
   simple=empty['shape']==[0]
   if population==228:
    base=(len(shape)==6 or len(shape)==1 and ((strides==[1]and shape[0]in(32,33))or(strides==[2]and shape[0]in(31,32,33,63,64,65))or(strides==[3]and shape[0]in(33,65))))
    selected=base and(simple or len(shape)==6 or shape==[32]and strides==[2])
   else:selected=simple or shape==[3,2,33]
   if scope=='full348':selected=True
   if not selected:continue
   need(math.prod(shape)==row['size'] and math.prod(empty['shape'])==0,'finite nonempty leaf and empty view')
   need(row['first_backward_words']==row['seed_words'] and row['second_version']==row['first_version']+1,'actual complete reference first values and versions')
   need(row['incoming'][1]['words']==[0]*row['size'] and row['incoming'][1]['shape']==shape and row['incoming'][1]['stride']==canonical(shape),'actual canonical zero incoming')
   geometry=row['first_grad_geometry'];need(geometry['shape']==shape and geometry['storage_offset']==0 and geometry['storage_bytes']==2*row['size'] and row['second_grad_strides']==geometry['stride'],'complete fixed gradient layout')
   for key in ('first_backward_words','second_backward_words'):
    physical_words(row[key],shape,geometry['stride'],0,row['size'])
   result.append(dict(id='reference%d-row%03d'%(population,index),population=population,original_row=index,expected=row))
   counts[population]+=1
 expected_counts={228:13,120:11}if scope=='debug24'else{228:228,120:120}
 need(counts==expected_counts and len(result)==sum(expected_counts.values()),'exact predetermined finite population')
 return result

def native(binary,output,scope):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'native observer runs under -I -S -B')
 sources=input_records();source_before=pin(Path(__file__).read_bytes());expected_plan=plan(scope)
 wire=load(HERE/'source/protocol.py','empty24_original_wire')
 decoder=load(HERE/'source/owner_memory.py','empty24_original_owner_memory')
 binary_before=pin(binary.read_bytes());need(binary_before==dict(bytes=11116544,sha256=NATIVE_SHA256),'one exact independently bound native2934 image')
 cas=output/'owners';cas.mkdir();snapshots=[];results=[];failures=[];total_frames=0
@@TENSOR@@
 for index,planned in enumerate(expected_plan):
  expected=planned['expected'];case=dict(id=planned['id'],dtype=6)
  directory=output/('case-%04d'%index);directory.mkdir()
  session=wire.Session(binary,directory=directory/'transport')
  events=[];held=[];clones=[];seeds=[]
@@OBSERVERS@@
  def read_value(token):
   memory,_=owner('observe-value');return tensor(memory,token)
@@CASE_BODY@@
@@FINISH@@

def main():
 parser=argparse.ArgumentParser(allow_abbrev=False)
 parser.add_argument('--output',type=Path,required=True);parser.add_argument('--binary',type=Path)
 parser.add_argument('--population',choices=('debug24','full348'),default='full348')
 parser.add_argument('--check-inputs',action='store_true');args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated flags and assertions')
 args.output.mkdir(parents=True,exist_ok=False)
 if args.check_inputs:
  sources=input_records();rows=plan(args.population);source_predicates()
  save(args.output/'report.json',dict(status='PASS_EMPTY_VIEW_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY',population=args.population,planned_cases=len(rows),backward_calls=2*len(rows),plan=rows,inputs=sources,native_executed=False,Torch_executed=False))
 else:
  need(args.binary is not None,'required actual binary');source_predicates();native(args.binary.resolve(strict=True),args.output,args.population)
if __name__=='__main__':main()
