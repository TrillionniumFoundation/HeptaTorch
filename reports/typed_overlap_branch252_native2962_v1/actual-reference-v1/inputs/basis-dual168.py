#!/usr/bin/env python3
"""Complete fixed-reference168 genuinely overlapping views of genuinely overlapping leaves."""
import argparse,ast,gzip,hashlib,importlib.util,itertools,json,math,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE_SHA256='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625'
INPUTS={'references/dual168.json.gz': (341573, 'd3c0697f244f4554202f316b0afe74027266788e6ca1c7b392c4c0ee1c7adbdf'), 'source/owner_client.py': (9780, 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'), 'source/owner_memory.py': (6156, '59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547'), 'source/protocol.py': (4215, '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'), 'special4_original.py': (25949, 'b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562')}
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
def check_tensor_actual(actual,expected,dtype,label):
 need(actual['descriptor_words'][72]==dtype and actual['shape']==expected['shape'] and actual['strides']==expected['stride'] and actual['physical_offset']==expected['storage_offset'],label+' exact dtype and geometry')
 need(actual['hex']==words_hex(expected['words']) and actual['full_storage_hex']==words_hex(expected['physical_words']) and len(bytes.fromhex(actual['full_storage_hex']))==expected['storage_bytes'] and actual['version']==expected['version'],label+' every logical/physical word and exact Version')

def plan(scope):
 need(scope=='full168','one complete different-view boundary population')
 raw=gzip.decompress((HERE/'references/dual168.json.gz').read_bytes())
 need(pin(raw)==dict(bytes=15444805,sha256='8c4292ab0750097fa152a22f6878458d685052451c0ba8ecb99832ebcd9c3545'),'whole actual168 reference including gzip CRC/EOF')
 report=json.loads(raw)
 need(report['status']=='PASS_FIXED_TORCH_TYPED_OVERLAP_DUAL168_OBSERVATIONS_ONLY' and report['cases_count']==168 and report['backward_calls']==504 and len(report['cases'])==168,'complete original independent reference')
 need(not report['native_HIA_executed'] and not report['numerical_qualification_granted'] and not report['candidate2954_qualified'] and not report['candidate2960_qualified'] and not report['candidate2962_qualified'] and report['selected_core_files_verified_against_wheel'] and report['all_recorded_inputs_unchanged'],'original reference-only observations')
 need(report['reference']['git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e' and report['reference']['cpu_capability']=='AVX2' and report['reference']['threads']==report['reference']['interop_threads']==1,'fixed actual reference target')
 layouts=[('pair_collision',[2,2],[1,1]),('row_broadcast',[2,3],[0,1]),('holey_four_way_collision',[4,4],[2,2]),('rank6_binomial_counts',[2]*6,[1]*6),('rank6_collision_vector_tail_holes',[2]*6,[1,1,2,4,8,32]),('rank6_all_zero',[2]*6,[0]*6),('rank6_visible_vector_boundary',[2]*6,[1,1,2,4,8,16])]
 result=[]
 for dtype in(5,6):
  finite={5:[0x3c00,0xc000,0x4300,0x3400],6:[0x3f80,0xc000,0x4060,0x3e80]}[dtype]
  positives={5:[0x3c00,0x4000,0x4200,0x4400],6:[0x3f80,0x4000,0x4040,0x4080]}[dtype]
  mixed={5:[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,1,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555],6:[0x7fc1,0xffc2,0x7f81,0xff82,0x7f80,0xff80,0,0x8000,1,0x8001,0x007f,0x807f,0x3f80,0xbf80,0x3eab,0xbeab]}[dtype]
  for label,shape,strides in layouts:
   addresses=[sum(i*s for i,s in zip(c,strides))for c in itertools.product(*(range(n)for n in shape))]
   count=math.prod(shape);extent=max(addresses)+1;capacity=extent+4;multiplicities=[addresses.count(i)for i in range(extent)]
   need(len(addresses)==count and len(set(addresses))<count,'complete genuinely overlapping leaf domain')
   views=[('wide_overlap_zero_origin',[2,extent+1,1],[1,1,1],0),('wide_overlap_leaf_origin',[2,extent+1,1],[1,1,1],1),('step2_overlap_zero_origin',[2,2,1],[2,2,1],0),('tail_overlap',[2,2,1],[1,1,1],extent)]
   for view_label,view_shape,view_strides,view_offset in views:
    view_count=math.prod(view_shape);view_addresses=[view_offset+sum(i*s for i,s in zip(c,view_strides))for c in itertools.product(*(range(n)for n in view_shape))]
    need(len(view_addresses)==view_count and len(view_shape)!=len(shape) and all(0<=a<capacity for a in view_addresses),'independent view rank and exact original-capacity bounds')
    need(view_count>0 and len(set(view_addresses))<view_count,'all four new view families are genuinely overlapping')
    for pattern,bits in(('positive_integers',positives),('mixed_special',mixed),('signed_zero',[0,0x8000])):
     index=len(result);row=report['cases'][index];identifier='d%d-%s-%s-%s'%(dtype,label,view_label,pattern)
     need(row['id']==identifier and row['dtype']==dtype and row['route']=='direct_view' and row['pattern']==pattern,'complete independent population order')
     need(row['layout']==dict(label=label,shape=shape,stride=strides,offset=1) and row['view_layout']==dict(label=view_label,shape=view_shape,stride=view_strides,offset=view_offset),'every original leaf and distinct view geometry')
     need(row['size']==count and row['view_size']==view_count and row['physical_extent']==extent and row['original_leaf_capacity_words']==capacity and row['all_relative_physical_addresses']==addresses and row['exact_integer_physical_multiplicities']==multiplicities and row['all_absolute_view_addresses']==view_addresses,'entire original leaf and view address populations')
     physical=[0x3555]*capacity
     for address in set(addresses):physical[1+address]=finite[address%4]
     leaf=dict(shape=shape,stride=strides,storage_offset=1,storage_bytes=2*capacity,version=0,words=[physical[1+a]for a in addresses],physical_words=physical)
     view=dict(shape=view_shape,stride=view_strides,storage_offset=view_offset,storage_bytes=2*capacity,version=0,words=[physical[a]for a in view_addresses],physical_words=physical)
     need(row['leaf']==row['leaf_after']==leaf and row['view']==row['view_after']==view and row['inputs_unchanged'],'all original physical leaf/view bytes and Versions unchanged')
     need(len(row['clones'])==len(row['clones_after'])==2 and row['clones_after']==row['clones'],'both complete unchanged clones')
     for clone in row['clones']:
      need(clone['shape']==view_shape and clone['storage_offset']==0 and clone['storage_bytes']==2*view_count and clone['version']==0 and clone['words']==view['words'] and physical_words(clone['words'],view_shape,clone['stride'],0,view_count)==clone['physical_words'],'entire observed dense clone including empty storage')
     need(len(row['steps'])==len(row['actual_incoming'])==len(row['seeds_after'])==3,'all three original backwards and actual incoming observations retained')
     for i,(step,rotation)in enumerate(zip(row['steps'],(0,5,11))):
      need(step['index']==i,'every original backward in exact order')
      seed_words=[bits[(j+rotation)%len(bits)]for j in range(view_count)];seed_strides=[2*s for s in canonical(view_shape)]
      seed_addresses=[1+sum(j*s for j,s in zip(c,seed_strides))for c in itertools.product(*(range(n)for n in view_shape))]
      seed_physical=[0x3555]*(max(seed_addresses)+4 if seed_addresses else 4)
      for address,word in zip(seed_addresses,seed_words):seed_physical[address]=word
      seed=dict(shape=view_shape,stride=seed_strides,storage_offset=1,storage_bytes=2*len(seed_physical),version=0,words=seed_words,physical_words=seed_physical)
      need(step['seed']==row['seeds_after'][i]==seed and step['seed_words']==seed_words and step['incoming']==row['actual_incoming'][i],'whole original seed physical words and incoming observations')
      need(len(step['clones'])==2 and len(step['held'])==3*(i+1) and bool(step.get('cleared'))==(i==1),'all three gradients and original clear lifecycle')
      wanted_shapes=[shape,view_shape,view_shape]
      for gradients in([step['leaf'],*step['clones']],step['held']):
       for j,gradient in enumerate(gradients):
        wanted=wanted_shapes[j%3]
        need(gradient['shape']==wanted and gradient['stride']==canonical(wanted) and gradient['storage_offset']==0 and gradient['storage_bytes']==2*math.prod(wanted) and gradient['words']==gradient['physical_words'],'every full gradient keeps its own leaf/view shape and exact storage')
      for key in('same_tensor_identity','same_storage_identity','same_storage_cdata_identity'):
       matrix=step[key];need(len(matrix)==len(step['held']) and all(len(r)==len(matrix)for r in matrix) and all(type(v)is bool for r in matrix for v in r),'entire original held identity matrix '+key)
     need(len(row['held_final'])==9,'all nine original retained gradient observations')
     result.append(dict(id=identifier,dtype=dtype,population=dtype,original_row=index,original_reference_status=report['status'],expected=row))
 need(len(result)==168 and len({x['id']for x in result})==168,'all168 cases without exclusions')
 return result



def native(binary,output,scope):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'native observer runs under -I -S -B')
 sources=input_records();source_before=pin(Path(__file__).read_bytes());expected_plan=plan(scope)
 wire=load(HERE/'source/protocol.py','empty24_original_wire')
 decoder=load(HERE/'source/owner_memory.py','empty24_original_owner_memory')
 binary_before=pin(binary.read_bytes());need(binary_before==dict(bytes=11214848,sha256=NATIVE_SHA256),'one exact independently bound overlap candidate image')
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
  expected=planned['expected'];case=dict(id=planned['id'],dtype=planned['dtype'])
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
   layout=expected['layout'];shape=layout['shape'];strides=layout['stride'];offset=layout['offset'];dtype=case['dtype']
   leaf_spec=expected['leaf'];capacity=len(leaf_spec['physical_words'])
   leaf=create(shape,strides,words_hex(leaf_spec['physical_words']),'overlapping-leaf',offset)
   original_leaf=read_value(leaf);check_tensor_actual(original_leaf,leaf_spec,dtype,'all original overlapping leaf bytes')
   for step in expected['steps']:
    spec=step['seed'];seed=create(spec['shape'],spec['stride'],words_hex(spec['physical_words']),'seed-%d'%step['index'],spec['storage_offset']);seeds.append(seed)
    check_tensor_actual(read_value(seed),spec,dtype,'entire fixed holey seed')
   need(call((202,1,1,leaf),'enable-grad')['value']==leaf,'enable actual leaf gradient preserves its public handle')
   view=None;current=leaf
   if expected['route']=='direct_view':
    view_spec=expected['view'];geo=raw_geometry(dtype,view_spec['shape'],view_spec['stride'],view_spec['storage_offset'],capacity)
    view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),'overlapping-direct-view')['value'];need(view>0,'actual overlapping direct view')
    current=view;check_tensor_actual(read_value(view),expected['view'],dtype,'entire direct alias geometry')
   for depth in range(2):
    current=call((60020,1,1,current,0,0,0,0),'clone-%d'%depth)['value'];need(current>0,'actual nonaliasing typed clone');clones.append(current)
    check_tensor_actual(read_value(current),expected['clones'][depth],dtype,'observed forward clone including permutation')
    need(call((60025,1,8,current,0,0,0,0),'retain-%d'%depth)['value']==1,'actual clone retain')
    need(call((60025,1,9,current,0,0,0,0),'retained-query-%d'%depth,True)['value']==1,'retained flag and complete readonly Owner')
   observations=[]
   for step in expected['steps']:
    i=step['index'];need(call((60025,1,2,current,seeds[i],1,0,0),'backward-%d'%i)['value']==1,'actual overlapping retained backward')
    observed=[]
    for j,(target,wanted)in enumerate(zip([leaf,*clones],[step['leaf'],*step['clones']])):
     family=60020 if j==0 else 60025
     token=call((family,1,3,target,0,0,0,0),'gradient-%d-%d'%(i,j))['value'];need(token>0,'actual bound gradient');held.append(token)
     actual=read_value(token);check_tensor_actual(actual,wanted,dtype,'step%d gradient%d'%(i,j));observed.append(actual)
    held_observed=[read_value(token)for token in held]
    for j,(actual,wanted)in enumerate(zip(held_observed,step['held'])):check_tensor_actual(actual,wanted,dtype,'step%d held%d'%(i,j))
    tensor_ids=[(t['node'],t['descriptor_words'][40])for t in held_observed]
    storage_ids=[t['descriptor_words'][27]for t in held_observed]
    tensor_alias=[[a==b for b in tensor_ids]for a in tensor_ids];storage_alias=[[a==b for b in storage_ids]for a in storage_ids]
    need(tensor_alias==step['same_tensor_identity']and storage_alias==step['same_storage_cdata_identity'],'all actual held tensor incarnations and StorageImpl identities including empty storages')
    observations.append(dict(index=i,gradients=observed,held=held_observed,same_tensor_identity=tensor_alias,same_storage_cdata_identity=storage_alias,original_reference_data_ptr_identity=step['same_storage_identity']))
    if step.get('cleared'):
     for j,target in enumerate([leaf,*clones]):
      family=60020 if j==0 else 60025
      need(call((family,1,4,target,0,0,0,0),'clear-gradient-%d'%j)['value']==1,'original complete gradient clear sequence')
   held_final=[read_value(token)for token in held]
   for j,(actual,wanted)in enumerate(zip(held_final,expected['held_final'])):check_tensor_actual(actual,wanted,dtype,'final held%d'%j)
   final_leaf=read_value(leaf);check_tensor_actual(final_leaf,expected['leaf_after'],dtype,'immutable complete leaf after all backwards')
   final_seeds=[read_value(token)for token in seeds]
   for j,(actual,wanted)in enumerate(zip(final_seeds,expected['seeds_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete seed%d'%j)
   final_clones=[read_value(token)for token in clones]
   for j,(actual,wanted)in enumerate(zip(final_clones,expected['clones_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete clone%d'%j)
   final_view=None if view is None else read_value(view)
   if final_view is not None:check_tensor_actual(final_view,expected['view_after'],dtype,'immutable direct-view alias')
   for i,token in enumerate(reversed(held)):call((147,1,5,token,0,0,0,0),'release-held-%d'%i)
   for i,token in enumerate(reversed(clones)):call((60025,1,7,token,0,0,0,0),'release-clone-%d'%i)
   if view is not None:call((211,1,4,view,0,0,0,0),'release-view')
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
   result=dict(id=planned['id'],dtype=case['dtype'],population=planned['population'],original_reference_row=planned['original_row'],original_reference_status=planned['original_reference_status'],status='PASS_OVERLAP_DUAL168_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE',reference=expected,observations=observations,held_final=held_final,final_leaf=final_leaf,final_seeds=final_seeds,final_clones=final_clones,final_view=final_view,final_live_object_counts=counts,final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True,frames=session.frames,actual_native_executed=True)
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
 report=dict(schema='heptatorch.typed-overlap-dual168.fixed-reference-native.v1',status=status,population=scope,cases=len(results),planned_cases=planned_count,planned_backward_calls=3*planned_count,results=results,failures=failures,frames=total_frames,owner_snapshots=len(snapshots),owner_logical_bytes=sum(r['bytes']for r in snapshots),complete_owner_files=len(owner_keys),native=binary_before,source=source_before,inputs=sources,reference_populations={'5':sum(x['population']==5 for x in expected_plan),'6':sum(x['population']==6 for x in expected_plan)},complete168_reference_population_passed=scope=='full168'and passed,whole_original_owner_predicates_preserved=True,all_unique_owner_payloads_completely_reread=True,actual_native_executed=True,Torch_executed=False,original_special4_replaced=False,original876_or_joint35_qualification_granted=False,complete_fixed_reference_environment_verified_here=False,full_pytorch_rewrite_complete=False)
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
 parser.add_argument('--population',choices=('full168',),default='full168')
 parser.add_argument('--check-inputs',action='store_true');args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated flags and assertions')
 args.output.mkdir(parents=True,exist_ok=False)
 if args.check_inputs:
  sources=input_records();rows=plan(args.population);source_predicates()
  save(args.output/'report.json',dict(status='PASS_OVERLAP_DUAL168_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY',population=args.population,planned_cases=len(rows),backward_calls=3*len(rows),plan=rows,inputs=sources,native_executed=False,Torch_executed=False))
 else:
  need(args.binary is not None,'required actual binary');source_predicates();native(args.binary.resolve(strict=True),args.output,args.population)
if __name__=='__main__':main()
