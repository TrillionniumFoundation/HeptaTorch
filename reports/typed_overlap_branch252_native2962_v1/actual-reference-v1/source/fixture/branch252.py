#!/usr/bin/env python3
"""Complete fixed-reference252 two overlapping view branches of one shared overlapping leaf."""
import argparse,ast,gzip,hashlib,importlib.util,itertools,json,math,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE_SHA256='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625'
INPUTS={'source/owner_client.py': (9780, 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'), 'source/owner_memory.py': (6156, '59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547'), 'source/protocol.py': (4215, '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'), 'special4_original.py': (25949, 'b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562'), 'references/branch252.json.gz': (1163130, '8bbe987159e803ecfdf7bedbe989d0dc6bfa4712f6f4a71cc9ad534510ebffd4'), 'source/branch252_reference_reader.py': (21147, '985c0a94299587b298eebff93201e29beaf754370639c84947da4055f1ceb65c'), 'references/branch252-population.json': (531885, '2f1c89d91b091cb3502bd69759d23ce38171c588e77f1761f2cde90c8216a016')}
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
 need(scope=='full252','one complete shared-leaf two-branch population')
 raw=gzip.decompress((HERE/'references/branch252.json.gz').read_bytes())
 need(pin(raw)=={'bytes': 53642670, 'sha256': '285cb85e519f4dc97766fb38bdd61c356c410cfff69d12a8e63cb1945dc81262'},'whole actual252 reference including gzip CRC/EOF')
 report=json.loads(raw);population=json.loads((HERE/'references/branch252-population.json').read_bytes())
 reader=load(HERE/'source/branch252_reference_reader.py','complete252_fixed_reference_reader')
 rows=reader.verify(report,population)
 need(rows is report['cases']and len(rows)==252,'every complete original fixed reference row without modification')
 return [dict(id=row['id'],dtype=row['dtype'],population=row['dtype'],original_row=i,original_reference_status=report['status'],expected=row)for i,row in enumerate(rows)]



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
  events=[];held=[];clones=[];seeds=[];views=[];branches=[];held_labels=[]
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
  def relations(values):
   tensors=[(x['node'],x['descriptor_words'][40])for x in values]
   storages=[x['descriptor_words'][27]for x in values]
   return ([[a==b for b in tensors]for a in tensors],[[a==b for b in storages]for a in storages])
  def storage_pointers(values):
   keys=[]
   for value in values:
    storage=value['storage_row_words']
    need(len(storage)==8 and storage[3]==len(bytes.fromhex(value['full_storage_hex'])),'complete observed Storage base and byte extent')
    keys.append(None if storage[3]==0 else storage[2])
   return [[a==b for b in keys]for a in keys]
  def stable_value(value):
   return (value['node'],value['descriptor_words'][40],value['descriptor_words'][27],
    value['shape'],value['strides'],value['physical_offset'],value['version'],value['hex'],value['full_storage_hex'])
  try:
   layout=expected['layout'];shape=layout['shape'];strides=layout['stride'];offset=layout['offset'];dtype=case['dtype']
   leaf_spec=expected['leaf'];capacity=len(leaf_spec['physical_words'])
   leaf=create(shape,strides,words_hex(leaf_spec['physical_words']),'overlapping-leaf',offset)
   original_leaf=read_value(leaf);check_tensor_actual(original_leaf,leaf_spec,dtype,'all original overlapping leaf bytes')
   for step in expected['steps']:
    spec=step['seed'];seed=create(spec['shape'],spec['stride'],words_hex(spec['physical_words']),'seed-%d'%step['index'],spec['storage_offset']);seeds.append(seed)
    check_tensor_actual(read_value(seed),spec,dtype,'entire fixed holey seed')
   need(call((202,1,1,leaf),'enable-grad')['value']==leaf,'enable actual leaf gradient preserves its public handle')
   need(expected['route']=='branched_direct_view','complete two-view shared-leaf route')
   for branch_index,view_spec in enumerate(expected['views']):
    geo=raw_geometry(dtype,view_spec['shape'],view_spec['stride'],view_spec['storage_offset'],capacity)
    view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),'overlapping-direct-view-%d'%branch_index)['value']
    need(view>0,'actual overlapping direct view');views.append(view)
    check_tensor_actual(read_value(view),view_spec,dtype,'entire direct alias geometry')
    current=view;branch=[]
    for depth in range(2):
     clone_index=2*branch_index+depth
     current=call((60020,1,1,current,0,0,0,0),'clone-%d'%clone_index)['value']
     need(current>0,'actual nonaliasing typed clone');clones.append(current);branch.append(current)
     check_tensor_actual(read_value(current),expected['clones'][clone_index],dtype,'observed forward clone including permutation')
     need(call((60025,1,8,current,0,0,0,0),'retain-%d'%clone_index)['value']==1,'actual clone retain')
     need(call((60025,1,9,current,0,0,0,0),'retained-query-%d'%clone_index,True)['value']==1,'retained flag and complete readonly Owner')
    branches.append(branch)
   need(len(views)==2 and len(set(views))==2 and len(clones)==4,'two distinct actual view handles and four clones')
   targets=[leaf,*clones];target_names=expected['target_names']
   input_tokens=[leaf,*views,*clones]
   input_before=[read_value(token)for token in input_tokens]
   input_tensor_before,input_storage_before=relations(input_before)
   need(input_tensor_before==expected['input_same_tensor_identity_before']and input_storage_before==expected['input_storage_cdata_identity_before'],'all actual seven-input Tensor and StorageImpl relations')
   for j,target in enumerate(targets):
    family=60020 if j==0 else 60025
    need(call((family,1,3,target,0,0,0,0),'initial-null-gradient-%d'%j)['value']==0,'all initial gradients are absent')
   observations=[];last_tokens=[None]*5
   for step in expected['steps']:
    i=step['index'];branch_index=step['branch_index']
    before_values=[None if token is None else read_value(token)for token in last_tokens]
    for j,(actual,wanted)in enumerate(zip(before_values,step['gradients_before'])):
     need((actual is None)==(wanted is None),'exact gradient nullability before backward')
     if actual is not None:check_tensor_actual(actual,wanted,dtype,'before step%d gradient%d'%(i,j))
    need(call((60025,1,2,branches[branch_index][-1],seeds[i],1,0,0),'backward-%d'%i)['value']==1,'actual selected-branch retained backward')
    observed=[];current_tokens=[]
    for j,(target,wanted)in enumerate(zip(targets,step['gradients'])):
     family=60020 if j==0 else 60025
     token=call((family,1,3,target,0,0,0,0),'gradient-%d-%d'%(i,j))['value']
     if wanted is None:
      need(token==0,'unvisited gradient remains absent');observed.append(None);current_tokens.append(None)
     else:
      need(token>0,'actual bound gradient');held.append(token);current_tokens.append(token)
      held_labels.append(dict(step=i,target_index=j,target=target_names[j]))
      actual=read_value(token);check_tensor_actual(actual,wanted,dtype,'step%d gradient%d'%(i,j));observed.append(actual)
    need([v is not None for v in observed]==step['gradient_presence'],'all five gradient target presence states')
    for j in step['unvisited_targets']:
     need((observed[j]is None)==(before_values[j]is None),'unvisited branch nullability unchanged')
     if observed[j]is not None:need(stable_value(observed[j])==stable_value(before_values[j]),'unvisited actual Tensor incarnation, storage, all words, geometry and Version unchanged')
    need(held_labels==step['held_labels'],'all actual held observations preserve target identity and order')
    held_observed=[read_value(token)for token in held]
    need(len(held_observed)==len(step['held']),'every original held gradient is present')
    for j,(actual,wanted)in enumerate(zip(held_observed,step['held'])):check_tensor_actual(actual,wanted,dtype,'step%d held%d'%(i,j))
    tensor_alias,storage_alias=relations(held_observed)
    storage_pointer_alias=storage_pointers(held_observed)
    need(storage_pointer_alias==step['same_storage_identity'],'complete actual held Storage base-pointer identity matrix')
    need(tensor_alias==step['same_tensor_identity']and storage_alias==step['same_storage_cdata_identity'],'all actual held tensor incarnations and StorageImpl identities')
    record=dict(index=i,branch_index=branch_index,gradients_before=before_values,gradients=observed,gradient_presence=[v is not None for v in observed],held=held_observed,held_labels=list(held_labels),same_tensor_identity=tensor_alias,same_storage_cdata_identity=storage_alias,same_storage_identity=storage_pointer_alias,original_reference_data_ptr_identity=step['same_storage_identity'],unvisited_branch_unchanged=True)
    last_tokens=current_tokens
    if step.get('cleared'):
     for j,target in enumerate(targets):
      family=60020 if j==0 else 60025
      need(call((family,1,4,target,0,0,0,0),'clear-gradient-%d'%j)['value']==1,'original complete gradient clear sequence')
     for j,target in enumerate(targets):
      family=60020 if j==0 else 60025
      need(call((family,1,3,target,0,0,0,0),'verify-null-after-clear-%d'%j)['value']==0,'every leaf and retained clone gradient actually cleared')
     last_tokens=[None]*5
     after_clear=[read_value(token)for token in held]
     for j,(actual,wanted)in enumerate(zip(after_clear,step['held_after_clear'])):check_tensor_actual(actual,wanted,dtype,'clear held%d'%j)
     need([stable_value(v)for v in after_clear]==[stable_value(v)for v in held_observed],'clearing all five gradients preserves every held allocation and Version')
     record.update(cleared=True,held_after_clear=after_clear,gradients_after_clear=[None]*5)
    observations.append(record)
   held_final=[read_value(token)for token in held]
   need(len(held_final)==11 and held_labels==expected['held_labels_final'],'all eleven final held observations')
   for j,(actual,wanted)in enumerate(zip(held_final,expected['held_final'])):check_tensor_actual(actual,wanted,dtype,'final held%d'%j)
   final_tensor_alias,final_storage_alias=relations(held_final)
   final_storage_pointer_alias=storage_pointers(held_final)
   need(final_storage_pointer_alias==expected['held_final_same_storage_identity'],'complete actual final held Storage base-pointer identity matrix')
   need(final_tensor_alias==expected['held_final_same_tensor_identity']and final_storage_alias==expected['held_final_same_storage_cdata_identity'],'complete final held Tensor and StorageImpl identities')
   final_leaf=read_value(leaf);check_tensor_actual(final_leaf,expected['leaf_after'],dtype,'immutable complete leaf after all backwards')
   final_seeds=[read_value(token)for token in seeds]
   for j,(actual,wanted)in enumerate(zip(final_seeds,expected['seeds_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete seed%d'%j)
   final_clones=[read_value(token)for token in clones]
   for j,(actual,wanted)in enumerate(zip(final_clones,expected['clones_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete clone%d'%j)
   final_views=[read_value(token)for token in views]
   for j,(actual,wanted)in enumerate(zip(final_views,expected['views_after'])):check_tensor_actual(actual,wanted,dtype,'immutable complete view%d'%j)
   input_after=[final_leaf,*final_views,*final_clones]
   input_tensor_after,input_storage_after=relations(input_after)
   need(input_tensor_after==expected['input_same_tensor_identity_after']==input_tensor_before and input_storage_after==expected['input_storage_cdata_identity_after']==input_storage_before,'all original seven-input identities unchanged')
   for i,token in enumerate(reversed(held)):call((147,1,5,token,0,0,0,0),'release-held-%d'%i)
   for i,token in enumerate(reversed(clones)):call((60025,1,7,token,0,0,0,0),'release-clone-%d'%i)
   for i,view in enumerate(reversed(views)):call((211,1,4,view,0,0,0,0),'release-view-%d'%i)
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
   result=dict(id=planned['id'],dtype=case['dtype'],population=planned['population'],original_reference_row=planned['original_row'],original_reference_status=planned['original_reference_status'],status='PASS_OVERLAP_BRANCH252_EXACT_REFERENCE_NATIVE_AND_LIFECYCLE',reference=expected,observations=observations,held_final=held_final,final_leaf=final_leaf,final_seeds=final_seeds,final_clones=final_clones,final_views=final_views,held_labels=held_labels,held_final_same_storage_identity=final_storage_pointer_alias,input_same_tensor_identity_before=input_tensor_before,input_storage_cdata_identity_before=input_storage_before,input_same_tensor_identity_after=input_tensor_after,input_storage_cdata_identity_after=input_storage_after,hook_callback_execution_qualified=False,final_live_object_counts=counts,final_descriptor_arena_pages=page_records,all_public_and_autograd_objects_released=True,frames=session.frames,actual_native_executed=True)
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
 report=dict(schema='heptatorch.typed-overlap-branch252.fixed-reference-native.v1',status=status,population=scope,cases=len(results),planned_cases=planned_count,planned_backward_calls=3*planned_count,results=results,failures=failures,frames=total_frames,owner_snapshots=len(snapshots),owner_logical_bytes=sum(r['bytes']for r in snapshots),complete_owner_files=len(owner_keys),native=binary_before,source=source_before,inputs=sources,reference_populations={'5':sum(x['population']==5 for x in expected_plan),'6':sum(x['population']==6 for x in expected_plan)},complete252_reference_population_passed=scope=='full252'and passed,whole_original_owner_predicates_preserved=True,all_unique_owner_payloads_completely_reread=True,actual_native_executed=True,Torch_executed=False,original_special4_replaced=False,original876_or_joint35_qualification_granted=False,complete_fixed_reference_environment_verified_here=False,hook_callback_execution_qualified=False,original168_qualification_granted=False,full_pytorch_rewrite_complete=False)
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
 parser.add_argument('--population',choices=('full252',),default='full252')
 parser.add_argument('--check-inputs',action='store_true');args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated flags and assertions')
 args.output.mkdir(parents=True,exist_ok=False)
 if args.check_inputs:
  sources=input_records();rows=plan(args.population);source_predicates()
  save(args.output/'report.json',dict(status='PASS_OVERLAP_BRANCH252_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY',population=args.population,planned_cases=len(rows),backward_calls=3*len(rows),plan=rows,inputs=sources,native_executed=False,Torch_executed=False))
 else:
  need(args.binary is not None,'required actual binary');source_predicates();native(args.binary.resolve(strict=True),args.output,args.population)
if __name__=='__main__':main()
