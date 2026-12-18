#!/usr/bin/env python3
"""Complete Half 348-case empty-view gate, with a separate 24-case integration debug subset.

No reference execution is available here. The complete immutable actual Half reference report
is an input, and the original protocol and full Owner predicates are retained.
"""
import argparse,ast,gzip,hashlib,importlib.util,itertools,json,math,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE_SHA256='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b'
INPUTS={
 'special4_original.py':(25949,'b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562'),
 'source/owner_client.py':(9780,'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'),
 'source/protocol.py':(4215,'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'),
 'source/owner_memory.py':(6156,'59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547'),
 'references/reference348.json.gz':(77635,'42ca46a890c8c72d6144117db5115b31dae5d80e81eb0999ec4d3942b5dc7ee8')}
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
  raw=gzip.decompress((HERE/'references/reference348.json.gz').read_bytes())
  need(pin(raw)==dict(bytes=6561321,sha256='c23663e17d15e0e2574e184c1ab132412f8d657f345956dc6bba7fe70cab5972'),'entire actual Half report and gzip CRC/EOF')
  report=json.loads(raw)
  expected_status='PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY'
  need(report['status']==expected_status and report['cases_count']==len(report['cases'])==348,'complete original reference population')
  need(report['reference']['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and report['reference']['cpu_capability']=='AVX2','fixed actual reference')
  for index,row in enumerate(report['cases'][:228] if population==228 else report['cases'][228:]):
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
    actual_physical=row['first_grad_physical_words' if key=='first_backward_words' else 'second_grad_physical_words']
    need(physical_words(row[key],shape,geometry['stride'],0,row['size'])==actual_physical,'all actual Half physical gradient words')
   result.append(dict(id='f16-reference%d-row%03d'%(population,index),population=population,original_row=index,expected=row))
   counts[population]+=1
 expected_counts={228:13,120:11}if scope=='debug24'else{228:228,120:120}
 need(counts==expected_counts and len(result)==sum(expected_counts.values()),'exact predetermined finite population')
 return result

def native(binary,output,scope):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'native observer runs under -I -S -B')
 sources=input_records();source_before=pin(Path(__file__).read_bytes());expected_plan=plan(scope)
 wire=load(HERE/'source/protocol.py','empty24_original_wire')
 decoder=load(HERE/'source/owner_memory.py','empty24_original_owner_memory')
 binary_before=pin(binary.read_bytes());need(binary_before==dict(bytes=11128832,sha256=NATIVE_SHA256),'one exact independently bound native2939 image')
 cas=output/'owners';cas.mkdir();snapshots=[];results=[];failures=[];total_frames=0
 def tensor(memory,token):
     row=memory.row(1,token);node=memory.node(row[6])
     need(node[24]==token and node[25]&0xffffffff>0 and node[30]==node[38]==1,
          "whole live public descriptor generation and ownership")
     rank,count,dtype=node[0],node[1],node[72]
     need(rank<=64 and dtype in (5,6),"finite rank-N typed descriptor")
     if rank<=4:
         shape=list(node[12:12+rank]);strides=list(node[16:16+rank])
     else:
         index=row[6]
         need(node[12]==decoder.UNION_TAG and node[15:20]==(index,node[40],rank,0,0),
              "complete rank-N geometry union identity")
         geometry_hold,geometry_bytes=node[13:15]
         need(geometry_bytes==64+16*rank,"exact rank-N geometry allocation length")
         hold=memory.row(6,geometry_hold)
         need(hold[3:]==(1,4,index,node[40],geometry_bytes),"complete private geometry hold")
         geometry_storage,geometry_raw=memory.storage(hold[2])
         need(geometry_storage[3]==geometry_bytes and geometry_storage[5]==geometry_storage[6]==1
              and geometry_storage[7]==0,"one strong geometry owner and its implicit weak reference")
         words=struct.unpack("<"+"Q"*(geometry_bytes//8),geometry_raw)
         need(words[:8]==(decoder.GEOMETRY_MAGIC,1,rank,index,node[40],count,geometry_bytes,0),
              "complete geometry header binds exact descriptor and incarnation")
         shape=list(words[8:8+rank]);strides=list(words[8+rank:])
     need(math.prod(shape)==count,"complete scalar or inline shape")
     storage,physical=memory.storage(node[27]);version=memory.row(3,node[28])
     need(node[29]%2==0,"complete aligned typed offset")
     data=bytearray()
     for coordinates in itertools.product(*(range(x) for x in shape)):
         at=node[29]+2*sum(i*s for i,s in zip(coordinates,strides))
         need(0<=at<=len(physical)-2,"each actual physical typed address")
         data.extend(physical[at:at+2])
     return dict(hex=data.hex(),version=version[2],descriptor_words=list(node),
         tensor_row_words=list(row),storage_row_words=list(storage),
         version_row_words=list(version),shape=shape,strides=strides,
         token=token,node=row[6],full_storage_hex=physical.hex(),physical_offset=node[29]//2)

 for index,planned in enumerate(expected_plan):
  expected=planned['expected'];case=dict(id=planned['id'],dtype=5)
  directory=output/('case-%04d'%index);directory.mkdir()
  session=wire.Session(binary,directory=directory/'transport')
  events=[];held=[];clones=[];seeds=[]
  def owner(label):
      raw=session.owner();identity=pin(raw["bytes"]);key=identity["sha256"]
      target=cas/(key+".bin.gz")
      if not target.exists():
          with gzip.open(target,"wb") as f:f.write(raw["bytes"])
      else:
          with gzip.open(target,"rb") as f:need(f.read()==raw["bytes"],"whole exact repeated Owner")
      record=dict(case=index,label=label,pointer=raw["pointer"],**identity)
      snapshots.append(record);events.append(dict(owner=record))
      if not raw["bytes"]:
          need(raw["pointer"] == 0 and session.frames == 0,
               "only the pristine native process has an absent Owner")
          return None,raw
      return decoder.Memory(raw["bytes"]),raw
  def call(command,label,readonly=False):
      before_mem,before=owner(label+":before")
      response=session.run([command])[0]
      after_mem,after=owner(label+":after")
      if readonly:
          need(all(before[k] == after[k] for k in ("bytes", "length", "live")),
               "every Owner byte, length and liveness unchanged by readonly operation")
      events.append(dict(command_label=label,opcode=response["opcode"],value=response["value"],
          payload_hex=response["payload"].hex()))
      return response
  def create(shape,strides,data,label,offset=0):
      g=raw_geometry(case["dtype"],shape,strides,offset,len(bytes.fromhex(data))//2)
      b=bytes.fromhex(data)
      answer=call((147,1,1,wire.Payload(g),len(g),wire.Payload(b),len(b),0),label)
      need(answer["value"]>0 and not answer["payload"],"fresh native typed factory")
      return answer["value"]

  def read_value(token):
   memory,_=owner('observe-value');return tensor(memory,token)
  try:
   layout=expected['layout'];shape=layout['shape'];strides=layout['stride'];offset=layout['offset']
   count=expected['size'];capacity=offset+sum((n-1)*s for n,s in zip(shape,strides))+1
   leaf_hex=words_hex([0]*capacity)
   leaf=create(shape,strides,leaf_hex,'leaf',offset)
   original_leaf=read_value(leaf)
   need(original_leaf['hex']==words_hex([0]*count) and original_leaf['shape']==shape and original_leaf['strides']==strides and original_leaf['physical_offset']==offset and original_leaf['full_storage_hex']==leaf_hex,'whole original leaf storage including physical holes')
   call((202,1,1,leaf),'enable-grad')
   first_seed_hex=words_hex(expected['seed_words'])
   first_seed=create(shape,canonical(shape),first_seed_hex,'first-seed',0);seeds.append(first_seed)
   seed_initial=read_value(first_seed)
   need(seed_initial['hex']==first_seed_hex and seed_initial['full_storage_hex']==first_seed_hex and seed_initial['strides']==canonical(shape) and seed_initial['physical_offset']==0,'all actual first seed bytes and geometry')
   first_graph=call((60020,1,1,leaf,0,0,0,0),'first-identity-clone')['value'];clones.append(first_graph)
   need(first_graph>0 and read_value(first_graph)['hex']==original_leaf['hex'],'actual original clone values')
   need(call((60025,1,2,first_graph,first_seed,1,0,0),'first-backward')['value']==1,'actual first retained backward')
   first_gradient=call((60020,1,3,leaf,0,0,0,0),'first-leaf-gradient')['value']
   need(first_gradient>0,'first leaf gradient exists');held.append(first_gradient)
   geometry=expected['first_grad_geometry'];first_actual=read_value(first_gradient)
   first_storage=words_hex(physical_words(expected['first_backward_words'],shape,geometry['stride'],0,count))
   need(first_actual['hex']==words_hex(expected['first_backward_words']) and first_actual['version']==expected['first_version'],('exact first gradient words and actual reference version',planned['id'],expected['first_version'],first_actual))
   need(first_actual['shape']==shape and first_actual['strides']==geometry['stride'] and first_actual['physical_offset']==0 and first_actual['full_storage_hex']==first_storage,'all first gradient physical bytes and NOD layout')
   empty=expected['empty_layout'];g=raw_geometry(5,empty['shape'],empty['stride'],offset,capacity)
   view=call((211,1,1,leaf,wire.Payload(g),len(g),0,0),'empty-direct-view')['value']
   need(view>0,'actual empty as-strided view exists')
   empty_value=read_value(view)
   need(empty_value['hex']=='' and empty_value['shape']==empty['shape'] and empty_value['strides']==empty['stride'] and empty_value['physical_offset']==offset and empty_value['full_storage_hex']==leaf_hex,'complete empty view metadata shares unchanged leaf storage')
   empty_seed=create(empty['shape'],empty['seed_stride'],'','empty-seed',0);seeds.append(empty_seed)
   empty_seed_initial=read_value(empty_seed)
   need(empty_seed_initial['hex']==empty_seed_initial['full_storage_hex']=='' and empty_seed_initial['shape']==empty['shape'] and empty_seed_initial['strides']==empty['seed_stride'] and empty_seed_initial['physical_offset']==0,'complete empty seed has no physical payload')
   empty_graph=call((60020,1,1,view,0,0,0,0),'empty-clone')['value'];clones.append(empty_graph)
   need(empty_graph>0 and read_value(empty_graph)['hex']=='','actual empty clone')
   need(call((60025,1,2,empty_graph,empty_seed,1,0,0),'empty-backward')['value']==1,'actual empty-view backward')
   second_gradient=call((60020,1,3,leaf,0,0,0,0),'second-leaf-gradient')['value']
   need(second_gradient>0,'second leaf gradient exists');held.append(second_gradient)
   second_actual=read_value(second_gradient)
   second_storage=words_hex(physical_words(expected['second_backward_words'],shape,geometry['stride'],0,count))
   need(second_actual['hex']==words_hex(expected['second_backward_words']) and second_actual['version']==expected['second_version'],('every second gradient word and actual reference version',planned['id'],expected['second_version'],second_actual))
   need(second_actual['shape']==shape and second_actual['strides']==expected['second_grad_strides'] and second_actual['physical_offset']==0 and second_actual['full_storage_hex']==second_storage,'complete second physical layout and every scalar/vector position')
   held_actual=read_value(first_gradient)
   need(all(held_actual[k]==second_actual[k]for k in('hex','version','shape','strides','physical_offset','full_storage_hex')),'all held old gradient bytes and alias version update')
   need(second_actual['version']==first_actual['version']+1,'one actual version increment without normalizing initial version')
   final_leaf=read_value(leaf)
   need(all(final_leaf[k]==original_leaf[k]for k in('hex','shape','strides','physical_offset','full_storage_hex')),'all leaf and hole bytes unchanged')
   for token,initial in ((first_seed,seed_initial),(empty_seed,empty_seed_initial)):
    actual=read_value(token)
    need(all(actual[k]==initial[k]for k in('hex','version','shape','strides','physical_offset','full_storage_hex')),'whole immutable input seed across both backwards')
   for i,token in enumerate(reversed(held)):call((147,1,5,token,0,0,0,0),'release-held-%d'%i)
   for i,token in enumerate(reversed(clones)):call((60025,1,7,token,0,0,0,0),'release-clone-%d'%i)
   call((211,1,4,view,0,0,0,0),'release-view')
   call((211,1,4,leaf,0,0,0,0),'release-leaf')
   for i,token in enumerate(seeds):call((147,1,5,token,0,0,0,0),'release-seed-%d'%i)
   # BEGIN ORIGINAL COMPLETE CLEANUP
   memory,raw=owner("all-public-and-graph-owned-objects-released")
   counts={str(kind):sum(memory.q(decoder.BASE+128+((kind-1)*memory.slots+slot-1)*64+8)==1
                        for slot in range(1,memory.slots+1)) for kind in range(1,9)}
   # descriptor_page stores its owned page hold at 6144+8*page and
   # its tagged pool offset at4096+8*page; each page contains256*672B.
   page_holds=set();page_storages=set();page_records=[]
   for page in range(256):
       address=memory.q(4096+8*page);hold=memory.q(6144+8*page)
       if not address:
           need(hold==0,"absent descriptor page has no hold")
           continue
       need(address & decoder.TAG and hold not in page_holds,
            "one tagged actual descriptor page and unique owned hold")
       hold_row=memory.row(6,hold)
       need(hold_row[3:]==(1,0,0,0,0),"only the descriptor arena direct hold remains")
       storage_row,physical_page=memory.storage(hold_row[2])
       need(storage_row[2]==(address & (decoder.TAG-1)) and
            storage_row[3:]==(256*672,256*672,1,1,0) and
            len(physical_page)==256*672 and hold_row[2] not in page_storages,
            "exact descriptor page storage and sole strong ownership")
       page_holds.add(hold);page_storages.add(hold_row[2])
       page_records.append(dict(page=page,hold=hold,hold_words=list(hold_row),
           storage=hold_row[2],storage_words=list(storage_row)))
   live_tokens={kind:{memory.q(decoder.BASE+128+((kind-1)*memory.slots+slot-1)*64)<<32 |
                     kind<<24 | slot for slot in range(1,memory.slots+1)
                     if memory.q(decoder.BASE+128+((kind-1)*memory.slots+slot-1)*64+8)==1}
                for kind in range(1,9)}
   need(all(live_tokens[kind] == (page_storages if kind==2 else page_holds if kind==6 else set())
            for kind in range(1,9)),
        ("all eight object tables contain only precisely owned descriptor arena pages",counts))
   # END ORIGINAL COMPLETE CLEANUP
   result=dict(id=planned['id'],population=planned['population'],original_reference_row=planned['original_row'],status='PASS_EMPTY_VIEW_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE',reference=expected,first=first_actual,second=second_actual,held_alias_after=held_actual,final_live_object_counts=counts,final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True,frames=session.frames,actual_native_executed=True)
   results.append(result);save(directory/'result.json',result)
  except BaseException as error:
   failure=dict(id=planned['id'],error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),completed_native_frames=session.frames)
   failures.append(failure);save(directory/'failure.json',failure)
  finally:
   save(directory/'events.json',events)
   session.finish();total_frames+=session.frames
  save(output/'progress.json',dict(cases_completed=len(results),failures=failures,frames=total_frames))
  if failures:break

 save(output/'owner-snapshots.json',snapshots)
 owner_keys={row['sha256']for row in snapshots}
 need({p.name for p in cas.iterdir()}=={key+'.bin.gz'for key in owner_keys},'entire recorded Owner file population')
 for key in sorted(owner_keys):
  with gzip.open(cas/(key+'.bin.gz'),'rb')as stream:raw=stream.read()
  need(pin(raw)==next({k:r[k]for k in('bytes','sha256')}for r in snapshots if r['sha256']==key),'whole Owner gzip CRC/EOF and complete payload reread')
 need(input_records()==sources and pin(binary.read_bytes())==binary_before and pin(Path(__file__).read_bytes())==source_before,'all original source/reference and actual native inputs unchanged')
 planned_count=len(expected_plan);passed=len(results)==planned_count and not failures
 status=('PASS_'if passed else'FAIL_')+scope.upper()+'_EXACT_REFERENCE_NATIVE_AND_COMPLETE_OWNER_LIFECYCLE'
 report=dict(schema='heptatorch.f16-empty-view2939.fixed-reference-native.v1',status=status,population=scope,cases=len(results),planned_cases=planned_count,planned_backward_calls=2*planned_count,results=results,failures=failures,frames=total_frames,owner_snapshots=len(snapshots),owner_logical_bytes=sum(r['bytes']for r in snapshots),complete_owner_files=len(owner_keys),native=binary_before,source=source_before,inputs=sources,reference_populations={'228':sum(x['population']==228 for x in expected_plan),'120':sum(x['population']==120 for x in expected_plan)},complete348_reference_population_passed=scope=='full348'and passed,whole_original_owner_predicates_preserved=True,all_unique_owner_payloads_completely_reread=True,actual_native_executed=True,Torch_executed=False,original_special4_replaced=False,original876_or_joint35_qualification_granted=False,complete_fixed_reference_environment_verified_here=False,full_pytorch_rewrite_complete=False)
 save(output/'report.json',report)
 print(json.dumps({k:report[k]for k in('status','cases','frames','owner_snapshots','failures')}),flush=True)
 need(passed,'all requested exact-reference native cases')

def source_predicates():
 original=(HERE/'special4_original.py').read_text();actual=Path(__file__).read_text()
 need(pin(original.encode())==dict(bytes=25949,sha256=INPUTS['special4_original.py'][1]),'whole fixed original observer')
 def nested(text,name):
  tree=ast.parse(text);native_fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='native')
  found=[n for n in ast.walk(native_fn)if isinstance(n,ast.FunctionDef)and n.name==name]
  need(len(found)==1,'one complete original Owner observer '+name)
  return ast.dump(found[0],include_attributes=False)
 for name in('tensor','owner','call','create'):
  need(nested(actual,name)==nested(original,name),'entire original nested Owner predicate AST '+name)
 import textwrap
 begin='memory,raw=owner("all-public-and-graph-owned-objects-released")'
 original_cleanup=original[original.index('            '+begin):original.index('            result=dict(case=case,status="PASS_FINITE_INLINE_VIEW_CLONE_LIFECYCLE"')]
 actual_cleanup=actual[actual.index('   # BEGIN ORIGINAL COMPLETE CLEANUP')+len('   # BEGIN ORIGINAL COMPLETE CLEANUP\n'):actual.index('   # END ORIGINAL COMPLETE CLEANUP')]
 need(textwrap.dedent(actual_cleanup)==textwrap.dedent(original_cleanup),'whole original eight-table and descriptor-page cleanup text')
 return dict(original_observer=INPUTS['special4_original.py'],whole_nested_functions=['tensor','owner','call','create'],whole_cleanup_predicates_equal=True)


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
