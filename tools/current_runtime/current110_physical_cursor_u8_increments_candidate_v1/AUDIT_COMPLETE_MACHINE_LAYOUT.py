"""Read the entire two actual native link results and reconstruct every object text.
No compiler, linker, runtime child or source mutation is executed.
"""
from pathlib import Path
import hashlib,json,resource,signal,struct,time,types,zipfile
ROOT=Path(__file__).resolve().parent
BASE=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(a,b):raise TimeoutError('60second readonly machine-layout wall bound')
def sections(raw):
 h=struct.unpack_from('<16sHHIQQQIHHHHHH',raw)
 need(h[0][:7]==b'\x7fELF\x02\x01\x01'and h[1:4]==(1,62,1)and h[11:]==(64,9,4),'fixed ordinary nine-section x86_64 object')
 rows=[struct.unpack_from('<IIQQQQIIQQ',raw,h[6]+i*64)for i in range(9)]
 names=raw[rows[4][4]:rows[4][4]+rows[4][5]]
 result=[]
 for s in rows:
  need(s[4]+s[5]<=len(raw),'whole declared section extent')
  result.append(dict(name=names[s[0]:names.index(0,s[0])].decode(),type=s[1],flags=s[2],address=s[3],offset=s[4],bytes=s[5],link=s[6],info=s[7],alignment=s[8],entry_bytes=s[9]))
 return result
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(60);start=time.monotonic()
 watched={}
 def read(p):
  raw=p.read_bytes();watched[str(p)]=pin(raw);return raw
 def analyze(label,folder,package,report_pin,native_sha):
  report_raw=read(folder/'REPORT.json');need(pin(report_raw)==report_pin,'whole original actual build report')
  report=json.loads(report_raw);need(report['status']=='PASS_DIAGNOSTIC_BUILD_ONLY','original actual build status')
  image=read(folder/'heptatorch');need(pin(image)=={'bytes':16777216,'sha256':native_sha},'whole original actual image')
  h=struct.unpack_from('<16sHHIQQQIHHHHHH',image)
  need(h[0][:7]==b'\x7fELF\x02\x01\x01'and h[1:4]==(2,62,1)and h[4:7]==(4194480,64,0)and h[8:]==(64,56,2,0,0,0),'full fixed executable ELF header')
  ph=[struct.unpack_from('<IIQQQQQQ',image,h[5]+i*h[9])for i in range(h[10])]
  need(ph==[(1,5,0,4194304,4194304,len(image),len(image),4096),(1685382481,6,0,0,0,0,0,16)],'one complete RX load and nonexecutable RW stack request')
  objects=[];definitions={};cursor=4096;all_text=0;all_padding=0
  need(len(report['complete64_objects'])==64,'all64 objects')
  for record in report['complete64_objects']:
   name=record['name'];raw=read(folder/'objects'/(name+'.o'));need(pin(raw)==record['object'],'whole fixed actual object '+name)
   ss=sections(raw);text=ss[1];need(text['name']=='.text'and text['alignment']==16,'fixed text section and original16byte alignment')
   begin=(cursor+15)//16*16;need(not any(image[cursor:begin]),'whole actual inter-object zero alignment')
   strings=raw[ss[3]['offset']:ss[3]['offset']+ss[3]['bytes']];symbols=[]
   for at in range(ss[2]['offset'],ss[2]['offset']+ss[2]['bytes'],24):
    ni,info,other,index,value,size=struct.unpack_from('<IBBHQQ',raw,at);symbol_name=strings[ni:strings.index(0,ni)].decode();symbols.append(dict(name=symbol_name,info=info,other=other,section=index,value=value,size=size))
    if index==1 and info>>4==1:
     need(symbol_name and symbol_name not in definitions,'unique whole global definition');definitions[symbol_name]=begin+value
   objects.append(dict(name=name,raw=raw,sections=ss,symbols=symbols,start=begin,alignment_bytes=begin-cursor,text=raw[text['offset']:text['offset']+text['bytes']],object_pin=pin(raw),record=record))
   all_padding+=begin-cursor;all_text+=text['bytes'];cursor=begin+text['bytes']
  rows=[];relocation_count=0
  for obj in objects:
   ss=obj['sections'];rel=ss[6];need(rel['name']=='.rela.text'and rel['entry_bytes']==24 and rel['bytes']%24==0,'entire RELA text population')
   linked=bytearray(obj['text']);seen=set()
   for at in range(rel['offset'],rel['offset']+rel['bytes'],24):
    offset,info,addend=struct.unpack_from('<QQq',obj['raw'],at);symid=info>>32;kind=info&0xffffffff
    need(kind==4 and offset+4<=len(linked)and offset not in seen and symid<len(obj['symbols']),'all actual PLT32 relocation records');seen.add(offset)
    symbol=obj['symbols'][symid]
    if symbol['section']==1:target=obj['start']+symbol['value']
    else:
     need(symbol['section']==0 and symbol['name']in definitions,'actual imported symbol resolves once');target=definitions[symbol['name']]
    displacement=target+addend-(obj['start']+offset);need(-(1<<31)<=displacement<(1<<31),'original signed32 relocation extent')
    struct.pack_into('<i',linked,offset,displacement)
   actual=image[obj['start']:obj['start']+len(linked)]
   need(bytes(linked)==actual,'every complete relocated object text equals actual executable '+obj['name'])
   relocation_count+=len(seen)
   row=dict(name=obj['name'],object=obj['object_pin'],all9_sections=ss,actual_image_start=obj['start'],actual_image_end=obj['start']+len(linked),alignment_bytes=obj['alignment_bytes'],original_text=pin(obj['text']),whole_relocated_text=pin(bytes(linked)),whole_actual_image_text_equal=True,complete_relocations=len(seen),complete_symbol_records=len(obj['symbols']))
   if obj['name']=='scan3920v1_25':
    profile=json.loads(read(package/'PROFILE.json'));inspector_raw=read(package/profile['stack_inspector']['path']);need(pin(inspector_raw)['sha256']==profile['stack_inspector']['sha256'],'whole fixed original stack inspector')
    source=read(package/'source82/tools/current_runtime/source/units/scan3920v1_25.hepta');need(pin(source)==obj['record']['source'],'whole fixed actual provider source')
    inspector=types.ModuleType('fixed_original_machine_stack_inspector');exec(compile(inspector_raw,'<fixed-original-stack-inspector>','exec'),inspector.__dict__);view=inspector.inspect(source,obj['raw'])
    selected=[r for r in view['records']if r['name']=='to_view_sync_requires'];need(len(selected)==1,'sole whole actual target function')
    row['all_provider_functions_checked']=view['function_count'];row['to_view_sync_requires']=selected[0]
   rows.append(row)
  need(relocation_count==26596,'all actual external call relocations')
  need(cursor==4096+all_text+all_padding and not any(image[cursor:]),'whole effective code extent and all trailing page padding')
  rounded=(cursor+4095)//4096*4096;need(rounded==len(image)==report['all14_original_limits']['image_bytes'],'original exact image limit and 4096byte rounding')
  return dict(label=label,original_build_report=pin(report_raw),native=pin(image),ELF_header=pin(image[:64]),whole_header_startup_prefix=pin(image[:4096]),complete_program_headers=[dict(type=p[0],flags=p[1],offset=p[2],virtual_address=p[3],physical_address=p[4],file_bytes=p[5],memory_bytes=p[6],alignment=p[7])for p in ph],all64_objects=rows,total_object_text_bytes=all_text,total_inter_object_alignment_bytes=all_padding,first_object_text_offset=4096,effective_object_code_end=cursor,complete_final_zero_page_padding_bytes=len(image)-cursor,previous_page_end=len(image)-4096,bytes_beyond_previous_page=cursor-(len(image)-4096),full_relocated_text_bytes_equal=True,all26596_relocations_resolved=True,all14_original_limits=report['all14_original_limits'],image_headroom_bytes=0)
 old=analyze('physical-cursor-parent',BASE/'parent/native',BASE/'parent/source/package',{'bytes':430999,'sha256':'1ac388f3659c84c1e4cb4b3fdcac0419485da640fdfffca22920f62e8aeb30df'},'8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241')
 new=analyze('u8-increments-v1',BASE/'native-build',BASE/'source/package',{'bytes':389986,'sha256':'8c1dff815ba035ea949a33462c44ba12ff2edbd74aa1d884a8cc775f605b4c08'},'2c635b544f7ff86483b6e11435abf0b0d7eac0021550ad10f013cff535e19211')
 need(old['all14_original_limits']==new['all14_original_limits'],'all14 actual caps unchanged')
 for path,p in watched.items():need(pin(Path(path).read_bytes())==p,'every complete readonly input unchanged')
 result=dict(schema='heptatorch.u8-increments.complete-actual-linked-layout-audit.v1',status='PASS_ALL128_OBJECT_TEXTS_AND_ALL53192_RELOCATIONS_EQUAL_ACTUAL_IMAGES',parent=old,candidate=new,complete_read_inputs=watched,native_executed=False,original3043_qualification=None,wall_speedup_claimed=False,image_headroom_increase_claimed=False,elapsed_seconds=time.monotonic()-start)
 signal.alarm(0);raw=enc(result);target=ROOT/'COMPLETE_MACHINE_LAYOUT_REPORT.json'
 with target.open('xb')as f:f.write(raw)
 need(target.read_bytes()==raw,'whole actual report readback')
 print(json.dumps({'status':result['status'],'report':pin(raw),'elapsed_seconds':result['elapsed_seconds'],'parent_end':old['effective_object_code_end'],'candidate_end':new['effective_object_code_end'],'candidate_bytes_beyond_previous_page':new['bytes_beyond_previous_page']},sort_keys=True))
if __name__=='__main__':main()
