"""Bind this fixed source build to three own-child observation points."""
import hashlib,json,pathlib,stat,struct,types
def need(ok,why):
 if not ok:raise ValueError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p,pin=None):
 p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and p.resolve(strict=True)==p,'canonical regular source');raw=p.read_bytes();b=p.lstat();need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),'stable complete source')
 if pin is not None:need(ident(raw)==pin,'complete expected source: '+str(p))
 return raw
def object_parts(raw):
 need(raw[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<HH',raw,16)==(1,62),'x86-64 relocatable object');at=struct.unpack_from('<Q',raw,40)[0];n=struct.unpack_from('<H',raw,60)[0];need(n==9,'exact complete object section population');ss=[struct.unpack_from('<IIQQQQIIQQ',raw,at+64*i) for i in range(n)];text=raw[ss[1][4]:ss[1][4]+ss[1][5]];strings=raw[ss[3][4]:ss[3][4]+ss[3][5]];symbols=[]
 for at in range(ss[2][4],ss[2][4]+ss[2][5],24):
  name,info,other,section,value,size=struct.unpack_from('<IBBHQQ',raw,at);symbols.append(dict(name=strings[name:strings.index(0,name)].decode(),info=info,other=other,section=section,value=value,size=size))
 rel=[]
 need(ss[1][1]==1 and ss[2][1]==2 and ss[2][9]==24 and ss[2][6]==3 and ss[6][1]==4 and ss[6][9]==24 and ss[6][6]==2 and ss[6][7]==1,'complete typed source object sections')
 need(all(x[4]+x[5]<=len(raw) for x in ss) and ss[2][5]%24==0 and ss[6][5]%24==0,'whole object section bounds')
 for at in range(ss[6][4],ss[6][4]+ss[6][5],24):
  offset,info,addend=struct.unpack_from('<QQq',raw,at);rel.append(dict(offset=offset,type=info&0xffffffff,symbol=symbols[info>>32],addend=addend))
 return dict(text=text,symbols=symbols,relocations=rel)
def compare_text(parts,native,file_offset):
 text=parts['text'];actual=native[file_offset:file_offset+len(text)];need(len(actual)==len(text),'complete mapped module text');mask=set();rel=[]
 for row in parts['relocations']:
  at=row['offset'];need(row['type']==4 and row['addend']==-4 and 1<=at<=len(text)-4 and text[at-1]==actual[at-1]==0xe8,'complete declared direct-call relocation')
  for i in range(at,at+4):need(i not in mask,'nonoverlapping relocation');mask.add(i)
  rel.append(dict(**row,actual_hex=actual[at:at+4].hex(),actual_target_file_offset=file_offset+at+4+struct.unpack_from('<i',actual,at)[0]))
 need(all(actual[i]==text[i] for i in range(len(text)) if i not in mask),'all non-relocation native code bytes equal actual cold object')
 return dict(file_offset=file_offset,bytes=len(text),sha256=hashlib.sha256(actual).hexdigest(),non_relocation_bytes=len(text)-len(mask),all_non_relocation_bytes_equal=True,relocations=rel)
def bind(root,classifier):
 root=pathlib.Path(root);build=root/'actual/native';receipt=json.loads(read(build/'build.json'));need(receipt['status']=='PASS_NATIVE_BUILD_ONLY' and receipt['objects_reused'] is False,'independent cold build receipt')
 image=read(build/'heptatorch',dict(bytes=13352960,sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'));need(ident(image[:4096])==dict(bytes=4096,sha256='eb266b6b156ba60f761f2c59d005958def64a8d240ed8d2161ed978a43caf064'),'fixed complete wrapper prefix')
 phoff=struct.unpack_from('<Q',image,32)[0];ph=struct.unpack_from('<II6Q',image,phoff);need(ph[0]==1 and ph[2]==0 and ph[3]==0x400000,'fixed loaded image segment');base=ph[3]
 owners=read(build/'owners.o',dict(bytes=37264,sha256='f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727'));source=read(root/'input/partition/units/owners.hepta',dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'));parts=object_parts(owners)
 inspector_raw=read(root/'input/builder/tools/stack_budget/inspect_stack.py',dict(bytes=4962,sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'));inspector=types.ModuleType('fixed_own_observer_inspector');exec(compile(inspector_raw,'<complete fixed stack inspector>','exec'),inspector.__dict__);view=inspector.inspect(source,owners);functions={r['name']:r for r in view['records'] if not r['imported']}
 exported={s['name']:s for s in parts['symbols'] if s['section']==1 and s['name']};bases=[]
 for instruction,name in [(0x36a,'step'),(0x54c,'close')]:
  need(image[instruction]==0xe8,'fixed wrapper direct call');target=instruction+5+struct.unpack_from('<i',image,instruction+1)[0];bases.append(target-exported[name]['value'])
 need(bases==[13324560,13324560],'two independent wrapper calls locate same owners text');text_at=bases[0];owner_match=compare_text(parts,image,text_at)
 entry_relocations=[r for r in owner_match['relocations'] if r['symbol']['name']=='entry'];need(len(entry_relocations)==1,'one source Core call in Owner');entry_file=entry_relocations[0]['actual_target_file_offset'];need(entry_file==13196956,'independently resolved actual Core entry')
 matches=[]
 for unit in receipt['units']:
  raw=read(build/(unit['name']+'.o'),dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']));parsed=object_parts(raw);exports=[s for s in parsed['symbols'] if s['name']=='entry' and s['section']==1]
  if exports:need(len(exports)==1,'one entry per module');matches.append((unit,raw,parsed,exports[0]))
 need(len(matches)==1,'one actual exported Core definition');unit,raw,parsed,symbol=matches[0];core_base=entry_file-symbol['value'];core_match=compare_text(parsed,image,core_base)
 core_source=read(root/'input/partition/units'/(unit['name']+'.hepta'));need(hashlib.sha256(core_source).hexdigest()==unit['source_sha256'],'entire actual Core source module')
 core_view=inspector.inspect(core_source,raw);core_record=next(r for r in core_view['records'] if r['name']=='entry');need(not core_record['imported'] and core_record['offset']==symbol['value'] and core_record['size']==symbol['size'],'complete source definition and compiled entry agree')
 source_definition=classifier.program['definitions'][classifier.entry];need(source_definition['file']==unit['name']+'.hepta','same pure classifier Core definition')
 points=[dict(kind='Core-entry',address=base+entry_file,prefix_hex=image[entry_file:entry_file+16].hex(),source_definition={k:source_definition[k] for k in ('id','file','line','bytes','sha256','signature')})]
 for kind,name,join,call,line,slots in [
  ('scratch-allocation','tensor_step',0x2e8d,0x2de9,179,dict(ok=-0xf0,pointer=-0xe0,length=-0xd8,amount=-0xd0)),
  ('trial-allocation','make_trial',0x15d,0xb9,27,dict(ok=-0x80,pointer=-0x70,length=-0x68,amount=-0x60))]:
  f=functions[name];need(f['offset']<=call<join<f['offset']+f['size'],'observation points inside complete compiled source function')
  definition=classifier.program['definitions']['tensor_generator_owners01/'+name];need(definition['source'].count('buffer.try_new(')==1,'unique source allocation in whole function')
  call_bytes=b'\xe8'+struct.pack('<i',0x68ee-call-5);need(parts['text'][call:call+5]==call_bytes and parts['text'][f['offset']:f['offset']+f['size']].count(call_bytes)==1,'unique exact allocation-helper call')
  expected=b'\x48\x8b\x85'+struct.pack('<i',slots['ok'])+b'\x48\x85\xc0\x0f\x84';need(parts['text'][join:join+12]==expected,'actual load and branch of allocated Boolean')
  points.append(dict(kind=kind,address=base+text_at+join,prefix_hex=image[text_at+join:text_at+join+16].hex(),source_function='tensor_generator_owners01/'+name,source_line=line,source_definition={k:definition[k] for k in ('id','file','line','bytes','sha256','signature')},compiled_function=f,slots=slots,caller_return=base+text_at+call+5))
 need(parts['text'][0x695b:0x695d]==b'\x0f\x05' and parts['text'][0x6951:0x695b]==b'\x48\xb8'+struct.pack('<Q',9),'exact owners mmap syscall')
 return dict(schema='heptatorch.generator131.fixed-new-native.observation-bindings.v1',image=ident(image),image_base=base,owners_object=ident(owners),owners_source=ident(source),owners_text=owner_match,Core_module=unit['name'],Core_module_text=core_match,Core_object=ident(raw),Core_source=ident(core_source),Core_function_record=core_record,allocator_helper=dict(file_offset=text_at+0x68ee,bytes=0x95,sha256=hashlib.sha256(parts['text'][0x68ee:0x6983]).hexdigest(),complete_hex=parts['text'][0x68ee:0x6983].hex()),allocator_syscall_next=base+text_at+0x695d,breakpoints=points,ordinary_register_or_application_memory_changes_required=False)
