#!/usr/bin/env python3
"""Complete same-3c6 rel32/rel8 object, CFG and linked-image relation; no native execution."""
import argparse,ast,gzip,hashlib,importlib.util,json,math,os,re,resource,signal,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
DEPENDENCIES={
 "ORIGINAL_ABI3_DECODER.txt":(10326,"12fbfd3747ddfd62ddec44ed24986e9db85ae8956f4456f4dc8ccbf3918b7492"),
 "ORIGINAL_STACK_INSPECTOR.py":(4962,"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
 "ORIGINAL_TOOL_LINKER_AUTHORING.txt":(51305,"f11ad1ff2e5373c1fa976dbc5590693c196cb923c1734b0950f7fba76790cf90"),
 "ORIGINAL_COMPLETE_BUILDER.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "ORIGINAL_LOCAL_MACHINE64_ADAPTER.py":(15788,"04752e63609022827de1cd4aa4c417dbcc551c5fa4c2fe2281de3a796b19911a"),
 "ORIGINAL_COMPLETE_MACHINE64_CONTROLLER.py":(42183,"d04bdb4f6f39e32752c8cbe6df2caf35a6e3ef8fa914cbc99e5d2bed636fcdd8")}
FIXED={"old":{"build":(108578, "c5909c35016d645eee8d6d42de3220fa50be285043e7979d032d079cac0dea31"),"report":(211391, "143b815f240d8b1bd861913e98c34db5690b0121d181ac4b112e16cb2cd1019d"),"compiler":(704512, "4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"),"image":(16535552, "3b116ae68566479827faffa4eb06b7cef6b22f33369eba2fc7de2e79f35d10fa")},"new":{"build":(106872, "a438fe7c993fc5d0ec3a8582b8d44c62f237e1b7c470f69619941f4628b8e05b"),"report":(206026, "c62ae47c41a379adda80af7ef9caad0b84643cffaa532bda331579b16aa0bc3d"),"compiler":(729088, "77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"),"image":(16404480, "90d226cdcb9f58b71c71486f96ed7b217b96cc332dd4042d0d57cc79b2eafae7")}}
RUNTIME=(16395548,"3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b")
MANIFEST=(12270,"c78bb7c19dec192014011897903454acfc5048a2ae5ddc7fc3c33a1c8510ccb7")
LINKER=(450560,"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def identity(v):return {k:v[k]for k in("bytes","sha256")}
def strict(a,b):return json.dumps(a,sort_keys=True,allow_nan=False,separators=(",",":"))==json.dumps(b,sort_keys=True,allow_nan=False,separators=(",",":"))
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(items):
 result={}
 for k,v in items:need(k not in result,"duplicate JSON key");result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def physical(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode),"regular input");return {k:getattr(s,k)for k in FIELDS}
def read(path,want=None):
 path=Path(path);need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"ordinary absolute input")
 before=physical(path)
 with path.open("rb")as f:
  need({k:getattr(os.fstat(f.fileno()),k)for k in FIELDS}==before,"same opened input");raw=f.read()
  need({k:getattr(os.fstat(f.fileno()),k)for k in FIELDS}==before,"same opened input at EOF")
 need(physical(path)==before and len(raw)==before["st_size"],"whole stable input")
 p=pin(raw)
 if want is not None:need((p["bytes"],p["sha256"])==tuple(want),"fixed entire input "+str(path))
 row=dict(path=str(path),physical=before,content=p);need(str(path)not in WATCH or WATCH[str(path)]==row,"one identity per input")
 WATCH[str(path)]=row;return raw
def put(path,raw):
 with path.open("xb")as f:need(f.write(raw)==len(raw),"complete create-only result");f.flush()
 need(path.read_bytes()==raw,"whole written result");return pin(raw)
def mod(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__);return m
def fixed_functions(raw,path,names,extra):
 tree=ast.parse(raw,filename=str(path));nodes=[]
 for name in names:
  matches=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,"one entire fixed function "+name);nodes.append(matches[0])
 env=dict(extra);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),"exec",dont_inherit=True),env);return env
def bounded_uint(raw,at,width):
 need(type(at)is int and type(width)is int and 0<=at and 0<=width<=8 and at+width<=len(raw),"complete fixed-width read")
 return int.from_bytes(raw[at:at+width],"little")
def forbidden(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("read-only machine relation cannot launch a child/network")
def align(n,width):return(n+width-1)&~(width-1)
class Proof:
 def __init__(self,path):
  self.file=path.open("xb");self.gz=gzip.GzipFile(fileobj=self.file,mode="wb",compresslevel=6,mtime=0);self.h=hashlib.sha256();self.n=0;self.lines=0
 def add(self,row):
  raw=(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode();self.gz.write(raw);self.h.update(raw);self.n+=len(raw);self.lines+=1
 def finish(self):
  self.gz.close();self.file.close()
  return dict(decoded_bytes=self.n,decoded_sha256=self.h.hexdigest(),lines=self.lines)

SECTION_NAMES=b"\0.text\0.symtab\0.strtab\0.shstrtab\0.note.GNU-stack\0.rela.text\0.hia.interface\0.hia.stack\0"
SECTION_RULES=[(1,1,6,16,0),(7,2,0,8,24),(15,3,0,1,0),(23,3,0,1,0),(33,1,0,1,0),(49,4,0,8,24),(60,1,0,8,0),(75,1,0,8,0)]
def object_view(name,source,raw,inspector,author):
 need(64<=len(raw)<=LIMITS["object_bytes"],"original object-byte cap")
 h=struct.unpack_from("<16sHHIQQQIHHHHHH",raw)
 need(h[0]==b"\x7fELF\x02\x01\x01"+bytes(9)and h[1:6]==(1,62,1,0,0)and h[7:]==(0,64,0,0,64,9,4),"complete original ELF64 relocatable envelope")
 table=h[6];need(table>=64 and table+9*64==len(raw),"whole section table and exact file EOF")
 sections=[struct.unpack_from("<IIQQQQIIQQ",raw,table+64*i)for i in range(9)]
 need(sections[0]==(0,)*10,"complete null section")
 for i,(nm,kind,flags,alignment,item)in enumerate(SECTION_RULES,1):
  s=sections[i];need((s[0],s[1],s[2],s[3],s[8],s[9])==(nm,kind,flags,0,alignment,item),"entire canonical section descriptor")
  need(s[4]+s[5]<=table,"all section bytes precede table")
  need(s[6:8]==((3,2)if i==2 else(2,1)if i==6 else(0,0)),"whole section link/info fields")
 def data(i):
  s=sections[i];return raw[s[4]:s[4]+s[5]]
 text=data(1);need(sections[1][4]==64 and 0<len(text)<=1048576,"whole executable text bound")
 need(sections[2][4]==align(64+len(text),8)and sections[2][5]%24==0,"exact aligned symbol table")
 need(raw[64+len(text):sections[2][4]]==bytes(sections[2][4]-64-len(text)),"zero text-to-symbol padding")
 need(sections[3][4]==sections[2][4]+sections[2][5]and sections[4][4]==sections[3][4]+sections[3][5],"complete string table placement")
 need(data(4)==SECTION_NAMES and sections[5][4]==sections[4][4]+len(SECTION_NAMES)and sections[5][5]==0,"entire section names and GNU-stack section")
 need(sections[6][4]==align(sections[5][4],8)and sections[6][5]%24==0,"exact relocation placement")
 need(raw[sections[5][4]:sections[6][4]]==bytes(sections[6][4]-sections[5][4]),"zero relocation alignment")
 need(sections[7][4]==sections[6][4]+sections[6][5]and sections[8][4]==sections[7][4]+sections[7][5]and table==sections[8][4]+sections[8][5],"all interface/stack bytes accounted")
 interface=data(7);need(len(interface)>=64,"full interface header")
 ih=struct.unpack_from("<8Q",interface);count,n,exports,imports=ih[2:6]
 need(ih[0:2]==(3544414555398555976,3)and ih[6:]==(256,0)and 0<count<=n<=256 and 0<exports<=count and imports==count-exports and len(interface)==64+count*256,"complete ABI3 interface population")
 need(sections[2][5]==(count+2)*24,"complete interface/symbol population")
 strings=data(3);need(strings and strings[0]==0 and data(2)[:24]==bytes(24)and data(2)[24:48]==struct.pack("<IBBHQQ",0,3,0,1,0,0),"complete canonical local symbols")
 symbols=[];cursor=1;ordinals=set()
 for i in range(count):
  at=64+i*256;words=struct.unpack_from("<32Q",interface,at);ordinal,imported=words[:2]
  need(ordinal==i+2 and imported==int(i>=exports)and author["module_signature_valid"](interface,at)==1,"every complete parameter/result/effect contract")
  fnid=words[24];need(fnid<n and fnid not in ordinals,"unique interface function ordinal");ordinals.add(fnid)
  sym=struct.unpack_from("<IBBHQQ",raw,sections[2][4]+ordinal*24)
  need(sym[0]==cursor and sym[1:4]==(18,0,1-imported),"exact ordered global symbol fields")
  end=strings.find(b"\0",cursor);need(end>cursor,"complete global name");sname=strings[cursor:end].decode("ascii");need(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*",sname)is not None,"literal global function name");cursor=end+1
  symbols.append(dict(index=ordinal,name=sname,imported=bool(imported),function_ordinal=fnid,value=sym[4],size=sym[5],contract=words))
 need(cursor==len(strings),"complete string-table EOF")
 stack=data(8);need(len(stack)>=64,"complete stack header");sh=struct.unpack_from("<8Q",stack);width=(n+7)//8
 need(sh[:7]==(3688530920362559816,1,n,n-imports,64,width,40)and sh[7]in(0,2,3),"whole stack contract header")
 need(len(stack)==64+n*64+align(n*width,8),"whole stack matrix extent")
 view=inspector.inspect(source,raw);need(view["function_count"]==n and view["row_bytes"]==width,"original whole source/stack inspection")
 records=view["records"];end=0
 for i,r in enumerate(records):
  values=struct.unpack_from("<8Q",stack,64+i*64);ordinal,start,size,frame,symbol,imported,slots,reserved=values
  need(ordinal==i and not reserved and imported in(0,1),"whole stack record")
  if imported:need(start==size==frame==slots==0,"zero import frame")
  else:
   need(start==end and size>=15 and start+size<=len(text)and slots<=2047 and frame==(slots+2)*16+576 and 608<=frame<=33360,"complete contiguous local function and frame");end=start+size
  if symbol:
   s=symbols[symbol-2];need(s["function_ordinal"]==i and s["imported"]==bool(imported)and s["name"]==r["name"]and(s["value"],s["size"])==(start,size),"whole symbol-to-function extent")
  else:need(not imported,"import requires actual global symbol")
  r["slots"]=slots;r["raw_stack_record"]=values
 matrix=stack[64+n*64:64+n*64+n*width]
 need(stack[64+n*64+n*width:]==bytes(align(n*width,8)-n*width),"whole zero matrix padding")
 for i,r in enumerate(records):
  row=matrix[i*width:(i+1)*width]
  need(not(row[i//8]&(1<<(i%8)))and(not r["imported"]or row==bytes(width)),"no self/import outgoing matrix edge")
  if n%8:need(row[-1]>>(n%8)==0,"zero matrix unused bits")
 need(author["stack_helper_bytes"](text,0,len(text),end,sh[7])==1,"complete original exact helper tail")
 helpers={};pos=end
 if sh[7]==3:helpers["chain_drop"]=(pos,102);pos+=102
 if sh[7]>=2:helpers["calloc"]=(pos,149);helpers["free"]=(pos+149,47);pos+=196
 need(pos==len(text),"all executable bytes are functions or exact original helpers")
 relocations={};previous=-1
 for at in range(0,sections[6][5],24):
  off,info,addend=struct.unpack_from("<QQq",raw,sections[6][4]+at);kind,symbol=info&0xffffffff,info>>32
  need(off>previous and 0<off and off+4<=len(text)and kind==4 and addend==-4 and exports+2<=symbol<count+2,"complete strictly ordered PLT32 import relocation")
  need(text[off-1]==0xe8 and text[off:off+4]==bytes(4),"exact relocation is an E8 call operand")
  s=symbols[symbol-2];need(s["imported"],"relocation targets complete imported contract")
  relocations[off]=dict(offset=off,type=kind,symbol_index=symbol,name=s["name"],function_ordinal=s["function_ordinal"],addend=addend);previous=off
 return dict(name=name,raw=raw,source=source,text=text,sections=sections,interface=interface,symbols=symbols,stack_header=sh,stack_matrix=matrix,records=records,helpers=helpers,relocations=relocations,view=view,header=raw[:64])

def instruction_operands(raw):
 """Explicit register/address roles for the original decoder's entire admitted instruction set."""
 p=0;rex=0
 if 0x40<=raw[p]<=0x4f:rex=raw[p];p+=1
 op=raw[p];p+=1;second=None;modrm=None
 if op==0x0f:
  second=raw[p];p+=1
  if second in(0xaf,0xb6,0xbe,0xbf)or 0x40<=second<=0x4f or 0x90<=second<=0x9f:modrm=p
 elif op in(1,9,33,41,49,57,99,133,136,137,138,139,141,211,129,131,193,247):modrm=p
 reads=set();writes=set();full_writes=set();base=None;index=None;disp=0;mode=None;reg=None;rm=None;ea=set()
 if modrm is not None:
  byte=raw[modrm];mode=byte>>6;reg=((byte>>3)&7)+(8 if rex&4 else 0);rm=(byte&7)+(8 if rex&1 else 0);p=modrm+1
  if mode!=3:
   low=byte&7
   if low==5 and mode==0:raise AssertionError("RIP-relative data addressing is outside the exact code-layout relation")
   if low==4:
    sib=raw[p];p+=1;ib=((sib>>3)&7)+(8 if rex&2 else 0);bb=(sib&7)+(8 if rex&1 else 0)
    index=None if ((sib>>3)&7)==4 and not(rex&2)else ib
    base=None if mode==0 and(sib&7)==5 else bb
    if mode==0 and(sib&7)==5:disp=int.from_bytes(raw[p:p+4],"little",signed=True);p+=4
   else:base=rm
   if mode==1:disp=int.from_bytes(raw[p:p+1],"little",signed=True);p+=1
   elif mode==2:disp=int.from_bytes(raw[p:p+4],"little",signed=True);p+=4
   if base is not None:ea.add(base)
   if index is not None:ea.add(index)
   reads|=ea
 def read_rm():
  if mode==3:reads.add(rm)
 def write_rm(full=True):
  if mode==3:
   writes.add(rm)
   if full:full_writes.add(rm)
 def write_reg(full=True):
  writes.add(reg)
  if full:full_writes.add(reg)
 if modrm is not None:
  if op in(1,9,33,41,49):
   if op==49 and mode==3 and reg==rm:
    write_rm()
   else:reads.add(reg);read_rm();write_rm()
  elif op in(57,133):reads.add(reg);read_rm()
  elif op in(136,137):reads.add(reg);write_rm(full=op==137)
  elif op in(138,139,99):read_rm();write_reg(full=op!=138)
  elif op==141:need(mode!=3,"LEA must address memory");write_reg()
  elif op in(129,131):
   read_rm()
   if((raw[modrm]>>3)&7)!=7:write_rm()
  elif op in(193,211):
   read_rm();write_rm()
   if op==211:reads.add(1)
  elif op==247:
   extension=(raw[modrm]>>3)&7;read_rm()
   if extension in(2,3):write_rm()
   else:need(extension in(4,5,6,7),"complete admitted F7 extension");reads.add(0);writes|={0,2};full_writes|={0,2}
  elif op==0x0f:
   if second==0xaf:reads.add(reg);read_rm();write_reg()
   elif second in(0xb6,0xbe,0xbf):read_rm();write_reg()
   elif 0x40<=second<=0x4f:reads.add(reg);read_rm();write_reg()
   elif 0x90<=second<=0x9f:write_rm(False)
   else:raise AssertionError("unclassified admitted two-byte ModRM instruction")
  else:raise AssertionError("unclassified admitted ModRM instruction")
 else:
  if 0xb8<=op<=0xbf:writes.add(op-0xb8+(8 if rex&1 else 0));full_writes|=writes
  elif 0x50<=op<=0x57:reads.add(op-0x50+(8 if rex&1 else 0));reads.add(4);writes.add(4);full_writes.add(4)
  elif 0x58<=op<=0x5f:reads.add(4);writes|={4,op-0x58+(8 if rex&1 else 0)};full_writes|=writes
  elif op==0x99:reads.add(0);writes.add(2);full_writes.add(2)
  elif op==0x25:reads.add(0);writes.add(0);full_writes.add(0)
  elif op==0xf3:
   need(raw[p]in(0xa4,0xaa),"original REP instruction");reads|={1,7};writes|={1,7}
   if raw[p]==0xa4:reads.add(6);writes.add(6)
   else:reads.add(0)
   full_writes|=writes
  elif op==0xc9:reads.add(5);writes|={4,5};full_writes|=writes
  elif op==0xc3:reads.add(4);writes.add(4);full_writes.add(4)
  elif op==0xe8:reads.add(4);writes.add(4);full_writes.add(4)
  elif op in(0xe9,0xeb,0x90,0xfc,0xfd)or 0x70<=op<=0x7f:pass
  elif op==0x0f:need(second in(0x0b,0x05)or 0x80<=second<=0x8f,"complete non-ModRM two-byte instruction")
  else:raise AssertionError("unclassified original-decoder instruction "+raw.hex())
 return dict(opcode=op,second=second,rex=rex,modrm=modrm,mode=mode,reg=reg,rm=rm,base=base,index=index,displacement=disp,reads=reads,writes=writes,full_writes=full_writes)
def decoded_function(view,record,decoder,helper=False):
 start,end=record["offset"],record["offset"]+record["size"];text=view["text"];rows=[];pos=start
 while pos<end:
  code=decoder["stack_instruction"](text,pos,end)
  if code==0 and helper and text[pos:pos+2]==b"\x0f\x05":code=(5<<8)|2
  size,kind=code&255,code>>8
  need(0<size<=15 and pos+size<=end,"entire original machine instruction decodes: "+view["name"]+"/"+record["name"]+"@"+str(pos))
  raw=text[pos:pos+size];operands=instruction_operands(raw)
  if not helper:
   body=start+4+((record["decoded_frame"]+4095)//4096)*11
   need(kind!=4 or pos==start,"PUSH RBP only at original function entry")
   op=operands["opcode"]
   if 0x50<=op<=0x5f:need(raw==b"\x55"and pos==start,"only the original frame push")
   if 4 in operands["writes"]:
    need((raw==b"\x55"and pos==start)or kind==1 or op in(0xc9,0xc3)or(pos>=start+4 and pos<body and raw[:3]==b"\x48\x81\xec"),"stack pointer changes only original entry PUSH/prologue/CALL/LEAVE/RET: "+view["name"]+"/"+record["name"]+"@"+str(pos)+":"+raw.hex())
   if 5 in operands["writes"]:need(raw==b"\x48\x89\xe5"and pos==start+1 or op==0xc9,"frame pointer changes only original entry/LEAVE")
   if operands["base"]==5:
    width=0 if op==0x8d else 1 if op in(0x88,0x8a)or(op==0x0f and(operands["second"]in(0xb6,0xbe)or 0x90<=operands["second"]<=0x9f))else 2 if op==0x0f and operands["second"]==0xbf else 8 if operands["rex"]&8 else 4
    need(operands["index"]is None and -record["decoded_frame"]<=operands["displacement"]<0 and operands["displacement"]+width<=0,"direct frame-relative data excludes saved RBP and return address")
   if operands["base"]==4:
    need(raw==b"\x48\x8b\x04\x24"and start+4<=pos<body,"direct RSP read only original stack probe")
  rows.append(dict(offset=pos,size=size,kind=kind,raw=raw,operands=operands));pos+=size
 need(pos==end and rows,"full function instruction EOF")
 boundaries={r["offset"]:i for i,r in enumerate(rows)}
 for i,r in enumerate(rows):
  if not helper:
   if r["raw"]==b"\xc3":need(i>0 and rows[i-1]["raw"]==b"\xc9","RET consumes only original LEAVE-restored call return")
   if r["raw"]==b"\xc9":need(i+1<len(rows)and rows[i+1]["raw"]==b"\xc3","LEAVE immediately followed by original RET")
  if r["kind"]in(2,3):
   width=1 if r["kind"]==3 else 4;target=r["offset"]+r["size"]+int.from_bytes(r["raw"][-width:],"little",signed=True)
   lower=start if helper else start+4+((record["decoded_frame"]+4095)//4096)*11
   need(lower<=target<end and target in boundaries,"branch targets an exact instruction in same original function")
   r["target_index"]=boundaries[target]
 return rows
def call_target(view,instruction,providers,starts,helper_starts):
 operand=instruction["offset"]+instruction["size"]-4
 if operand in view["relocations"]:
  rel=view["relocations"][operand];name=rel["name"];need(name in providers,"complete original import provider")
  return dict(kind="import",function=name,global_id=providers[name]["id"],local_ordinal=rel["function_ordinal"],operand=operand,relocation_symbol=rel["symbol_index"])
 destination=instruction["offset"]+instruction["size"]+int.from_bytes(instruction["raw"][-4:],"little",signed=True)
 if destination in starts:
  target=starts[destination];return dict(kind="local",function=target["name"],global_id=view["name"]+"/"+target["name"],local_ordinal=target["ordinal"],operand=operand)
 need(destination in helper_starts,"complete direct E8 target is a function/helper start")
 name=helper_starts[destination];return dict(kind="helper",function=name,global_id=view["name"]+"/@"+name,operand=operand)
ACTUAL_OLD_ROLES={}
PAIR_CONTEXT=None
def bind_actual_pair_and_current_machine(binding_path,machine_report_path,machine_terminal_path,old_cold,new_cold,proof):
 global ACTUAL_OLD_ROLES,PAIR_CONTEXT
 binding_raw=read(binding_path,(5496,"81e52674eb4d40d1ec9f4393911f24da152fc70406160843ac21744a5e47ada4"));binding=parse(binding_raw)
 need(binding["schema"]=="heptatorch.rel8-exact3c6.paired-fixed-inputs.v1"and binding["status"]=="PREPARED_FIXED_INPUTS_NO_PAIRED_RESULT","complete fixed input specification, not a result")
 need(strict(binding["original14_limits"],LIMITS)and strict(binding["source_counts"],COUNTS)and binding["imported_calls"]==27806,"entire current source counts and original limits")
 need(binding["source"]==dict(bytes=RUNTIME[0],sha256=RUNTIME[1])and binding["historical_recovery_mapping_used"]is False and binding["formal_D7_qualification_inherited"]is False,"new actual3c6 identity only")
 need(binding["old_actual_116_physical_inputs_must_still_match"]is True and binding["new_actual_116_physical_inputs_must_still_match"]is True,"both actual physical populations required")
 need(binding["old"]["cold"]==str(old_cold)and binding["new"]["cold"]==str(new_cold),"fixed exact two cold roots")
 need(binding["machine"]["report"]["path"]==str(machine_report_path)and binding["machine"]["terminal"]["path"]==str(machine_terminal_path),"fixed actual machine roles")
 actual_sides={}
 for side,cold in (("old",old_cold),("new",new_cold)):
  spec=binding[side]
  need(spec["report"]["path"]==str(cold.parent/"REPORT.json")and spec["build"]["path"]==str(cold/"build.json")and spec["image"]["path"]==str(cold/"heptatorch"),"entire exact role paths")
  need(tuple(identity(spec["report"]).values())==FIXED[side]["report"]and tuple(identity(spec["build"]).values())==FIXED[side]["build"]and tuple(identity(spec["image"]).values())==FIXED[side]["image"],"actual fixed content roles")
  report_raw=read(Path(spec["report"]["path"]),FIXED[side]["report"]);S=parse(report_raw)
  build_raw=read(Path(spec["build"]["path"]),FIXED[side]["build"]);J=parse(build_raw)
  need(pin(report_raw)["git_blob_sha"]==spec["report"]["git_blob_sha"]and pin(build_raw)["git_blob_sha"]==spec["build"]["git_blob_sha"],"whole original report/build Git identity")
  originals=S["whole_inputs_before"]
  need(len(originals)==116 and len(J["inputs"])==70 and S["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and S["whole_inputs_after_equal"]is True,"entire actual116/70 role populations")
  maps=[]
  for key,row in originals.items():
   need(key==row["path"],"one exact original input key")
   p=Path(key);raw=read(p,(row["bytes"],row["sha256"]))
   need(pin(raw)["git_blob_sha"]==row["git_blob_sha"],"whole actual input Git identity")
   v=physical(p)
   need([v[k]for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]==row["physical_fields"],"same actual compiler input nine physical fields")
   if side=="old":ACTUAL_OLD_ROLES[key]=p
   maps.append(dict(original_role=key,current_path=str(p),current_physical=v,content=pin(raw),same_original_physical_fields=True))
  need(len(maps)==116 and len({r["current_path"]for r in maps})==116,"all116 distinct current physical roles")
  for key,row in J["inputs"].items():
   need(key in originals and identity(row)==identity(originals[key]),"all70 actual builder inputs joined to original116 roles")
  profile=spec["profile"];read(Path(profile["path"]),(profile["bytes"],profile["sha256"]))
  need(profile["path"]in originals and identity(profile)==identity(originals[profile["path"]]),"exact current package profile role")
  need(S["build"]["path"]==str(cold/"build.json")and identity(S["build"])==identity(pin(build_raw)),"original current build role unchanged")
  if side=="old":ACTUAL_OLD_ROLES[S["build"]["path"]]=cold/"build.json"
  actual_sides[side]=dict(report=pin(report_raw),build=pin(build_raw),all116_physical_roles=maps,all70_inputs_joined=True)
 machine_spec=binding["machine"]
 machine_raw=read(machine_report_path,(machine_spec["report"]["bytes"],machine_spec["report"]["sha256"]));machine=parse(machine_raw)
 terminal_raw=read(machine_terminal_path,(machine_spec["terminal"]["bytes"],machine_spec["terminal"]["sha256"]));terminal=parse(terminal_raw)
 need(machine["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and machine["error"]is None and machine["all_inputs_unchanged"]is True,"entire actual new complete MACHINE64 report")
 need(identity(machine["native"])==identity(binding["new"]["image"])and machine["native"]["path"]==str(new_cold/"heptatorch"),"same new actual machine image")
 need(identity(machine["actual_local65_report"])==identity(binding["new"]["report"])and machine["actual_local65_report"]["path"]==str(new_cold.parent/"REPORT.json"),"same new65/MACHINE role")
 need(machine["complete_actual_header_HIA_model_replayed"]is True and machine["all64_call_matrices_recomputed"]is True and machine["all64_machine_frames_decoded"]is True and machine["all14_limits_unchanged"]is True,"actual complete HIA header and machine observations")
 need(machine["units_decoded"]==64 and machine["imported_call_occurrences"]==27806 and machine["expected_source_counts"]==dict(functions=4715,blocks=45700,instructions=217090,external_calls=27806,unit_count=64),"actual full machine population")
 need(strict(machine["original14_limits"],LIMITS)and machine["local_policy"]==dict(wall_seconds=600,RLIMIT_AS=4294967296,nice=19,aggregate_cgroup_unavailable=True)and machine["elapsed_seconds"]<=600,"same original machine resource policy")
 need(machine["hard_resource_qualification"]is False and machine["cgroup_qualification"]is None and machine["full_SOURCE_admission"]is None and machine["Core"]is False and machine["full_PyTorch"]is False,"same machine qualification boundaries")
 need(machine["observed_RLIMIT_AS"]==[4294967296,4294967296]and machine["observed_RLIMIT_CPU"]==[-1,-1]and machine["observed_nice"]==19,"whole actual machine limit observations")
 need(terminal["status"]=="PASS"and terminal["exit_code"]==0 and all(terminal[k]is True for k in("stdout_EOF","stderr_EOF","wait_returned","actual_resources_pass"))and terminal["timed_out"]is False and terminal["elapsed_seconds"]<=600,"actual MACHINE wait/EOF/elapsed terminal")
 request_path=Path(machine_spec["request"]["path"])
 need(request_path==machine_terminal_path.parent/"REQUEST.json","exact machine supervisor request path")
 request_raw=read(request_path,(machine_spec["request"]["bytes"],machine_spec["request"]["sha256"]));request=parse(request_raw)
 need(identity(pin(request_raw))==identity(terminal["request"]),"actual terminal binds entire original request")
 need(request["schema"]=="heptatorch.local.machine64-readback.resource-request.v1"and request["cpu_seconds"]is None and request["wall_seconds"]==600 and request["RLIMIT_AS_bytes"]==4294967296 and request["nice"]==19 and request["observed_RLIMIT_CPU"]==[-1,-1],"complete original wrapper resources")
 need(request["native_started"]is False and request["aggregate_cgroup_qualification"]is False and terminal["native_started"]is False and terminal["aggregate_cgroup_qualification"]is False,"wrapper scope remains source/machine readback only")
 controller=machine_spec["controller"];wrapper=machine_spec["wrapper"]
 need(request["argv"]==["/usr/bin/python3","-I","-S","-B",controller["path"]],"exact actual machine invocation")
 control_raw=read(Path(controller["path"]),(controller["bytes"],controller["sha256"]))
 wrapper_raw=read(Path(wrapper["path"]),(wrapper["bytes"],wrapper["sha256"]))
 need(identity(pin(wrapper_raw))==identity(request["wrapper"]),"whole original wrapper identity")
 stream_rows={}
 for role in("stdout","stderr"):
  raw=read(machine_terminal_path.parent/role,(terminal[role]["bytes"],terminal[role]["sha256"]));stream_rows[role]=pin(raw)
  if role=="stderr":need(not raw,"actual machine stderr empty")
  else:
   text=raw.decode();need(text.count("\n")==1 and text.endswith("\n"),"one whole actual machine stdout record")
   observed=parse(raw)
   need(observed["status"]==machine["status"]and observed["error"]is None and observed["units_decoded"]==64 and observed["report"]["path"]==str(machine_report_path)and identity(observed["report"])==identity(pin(machine_raw)),"actual stdout whole report role")
   need(strict(observed["stack"],machine["stack"]),"actual stdout complete stack")
 comp=machine["complete_machine_proof"]
 need(strict(comp,machine_spec["proof"])and comp["decoded"]["bytes"]==4207298,"entire fixed new machine proof role")
 compressed=read(Path(comp["compressed"]["path"]),(comp["compressed"]["bytes"],comp["compressed"]["sha256"]))
 d=zlib.decompressobj();decoded=d.decompress(compressed,comp["decoded"]["bytes"]+1)
 need(d.eof and not d.unconsumed_tail and not d.unused_data and identity(pin(decoded))==identity(comp["decoded"]),"whole original machine proof exact decode/EOF")
 proof_doc=parse(decoded)
 need(proof_doc["all64_call_matrices_recomputed"]is True and proof_doc["all64_machine_frames_decoded"]is True and proof_doc["native_executed"]is False and proof_doc["hard_resource_qualification"]is False,"complete original proof observations and scope")
 need(identity(proof_doc["native"])==identity(binding["new"]["image"])and identity(proof_doc["actual_local65_report"])==identity(binding["new"]["report"])and identity(proof_doc["original_build"])==identity(binding["new"]["build"]),"entire proof bound to new actual original65")
 need(strict(proof_doc["original_processes"],parse(read(new_cold/"build.json",FIXED["new"]["build"]))["processes"]),"all65 actual process records in machine proof")
 for key,row in machine["watched_inputs"].items():
  need(key==row["path"],"one complete actual machine input role")
  read(Path(key),(row["bytes"],row["sha256"]))
 PAIR_CONTEXT=dict(binding=pin(binding_raw),actual_sides=actual_sides,
                   new_complete_machine_report=pin(machine_raw),new_machine_terminal=pin(terminal_raw),
                   new_machine_request=pin(request_raw),new_machine_controller=pin(control_raw),
                   original_machine_wrapper=pin(wrapper_raw),whole_machine_streams=stream_rows,
                   new_machine_complete_proof=dict(compressed=pin(compressed),decoded=pin(decoded)),
                   old_actual116_physical_identity_rechecked=True,new_actual116_physical_identity_rechecked=True,
                   historical_recovery_mapping_used=False,formal_D7_qualification_inherited=False,
                   new_machine_resource_scope="original local diagnostic; no transferred aggregate cgroup qualification")
 proof.add(dict(kind="actual-old-and-new3c6-machine-input-binding",**PAIR_CONTEXT))
 return PAIR_CONTEXT
def mapped_original_role(side,path):
 path=Path(path)
 if side=="old":
  need(str(path)in ACTUAL_OLD_ROLES,"exact previously admitted actual old role mapping "+str(path))
  return ACTUAL_OLD_ROLES[str(path)]
 return path

def exact_rel8_equivalence(old_raw,new_raw):
 """Only JMP E9->EB or JE 0F84->74; exact target equality is checked by decoded indices."""
 need(type(old_raw)is bytes and type(new_raw)is bytes,"ordinary exact instruction bytes")
 if len(old_raw)==5 and old_raw[:1]==b"\xe9":
  need(len(new_raw)==2 and new_raw[:1]==b"\xeb","only unconditional JMP rel32->rel8")
  kind="jmp";saving=3
 else:
  need(len(old_raw)==6 and old_raw[:2]==b"\x0f\x84"and len(new_raw)==2 and new_raw[:1]==b"\x74","only equal/ZF conditional JE rel32->rel8")
  kind="je";saving=4
 displacement=int.from_bytes(new_raw[1:],"little",signed=True)
 need(-128<=displacement<=127,"complete signed rel8 displacement")
 need(instruction_operands(old_raw)["reads"]==instruction_operands(new_raw)["reads"]==set()and instruction_operands(old_raw)["writes"]==instruction_operands(new_raw)["writes"]==set(),"branch encoding changes no register read/write effects")
 return kind,saving
def compare_unit(old,new,decoder,providers,proof,graph):
 need(old["source"]==new["source"]and old["interface"]==new["interface"]and old["stack_header"]==new["stack_header"]and old["stack_matrix"]==new["stack_matrix"],"entire source/ABI/effects/function ordinals/stack graph equal")
 need(len(old["records"])==len(new["records"])and list(old["helpers"])==list(new["helpers"]),"entire function and helper population")
 for a,b in zip(old["symbols"],new["symbols"]):need({k:v for k,v in a.items()if k not in("value","size")}=={k:v for k,v in b.items()if k not in("value","size")},"every complete symbolic ABI except relocated extent unchanged")
 starts=[{r["offset"]:r for r in v["records"]if not r["imported"]}for v in(old,new)]
 helper_starts=[{value[0]:name for name,value in v["helpers"].items()}for v in(old,new)]
 totals=dict(defined_functions=0,imported_functions=0,instructions=0,rel8_replacements=0,short_jmp_replacements=0,short_je_replacements=0,branch_bytes_saved=0,direct_calls=0,imported_calls=0,branches=0,helper_instructions=0,helper_calls=0)
 consumed=[set(),set()];function_rows=[]
 pairs=[(a,b,False)for a,b in zip(old["records"],new["records"])]
 for name in old["helpers"]:
  ao,az=old["helpers"][name];bo,bz=new["helpers"][name];need(az==bz and old["text"][ao:ao+az]==new["text"][bo:bo+bz],"complete pinned helper bytes unchanged")
  pairs.append((dict(name="@"+name,offset=ao,size=az,decoded_frame=0,imported=False),dict(name="@"+name,offset=bo,size=bz,decoded_frame=0,imported=False),True))
 for a,b,helper in pairs:
  need(a["name"]==b["name"]and a["imported"]==b["imported"],"whole ordered function name/import role")
  if not helper:
   need(all(a[k]==b[k]for k in("ordinal","decoded_frame","imported","calls_from_source","symbol","slots")),"all source call/frame/slot identities")
  if a["imported"]:
   totals["imported_functions"]+=1;continue
  A=decoded_function(old,a,decoder,helper);B=decoded_function(new,b,decoder,helper);need(len(A)==len(B),"one-to-one complete decoded instruction population")
  fkey=old["name"]+"/"+a["name"];called=set();edges=set();replacements=0;calls=[];branches=0;saved=0;shorts={"jmp":0,"je":0}
  proof.add(dict(kind="function",id=fkey,helper=helper,source_signature_ordinal=a.get("ordinal"),old_extent=[a["offset"],a["size"]],new_extent=[b["offset"],b["size"]],frame=a["decoded_frame"],instructions=len(A),source_calls=a.get("calls_from_source"),old_bytes=pin(old["text"][a["offset"]:a["offset"]+a["size"]]),new_bytes=pin(new["text"][b["offset"]:b["offset"]+b["size"]])))
  for i,(x,y)in enumerate(zip(A,B)):
   need(x["kind"]==y["kind"]or(x["kind"]==2 and y["kind"]==3),"only rel32 branch may change to rel8 class")
   relation="identical";target=None
   if x["kind"]==1:
    tx=call_target(old,x,providers,starts[0],helper_starts[0]);ty=call_target(new,y,providers,starts[1],helper_starts[1])
    need({k:v for k,v in tx.items()if k!="operand"}=={k:v for k,v in ty.items()if k!="operand"}and x["raw"][:-4]==y["raw"][:-4],"same complete call opcode, callee identity and relocation symbol")
    need(tx["global_id"]!=fkey,"no recursive machine call");target=tx["global_id"];edges.add(target);calls.append(dict(index=i,old=tx,new=ty))
    if tx["kind"]=="import":
     consumed[0].add(tx["operand"]);consumed[1].add(ty["operand"]);totals["imported_calls"]+=1
    if tx["kind"]!="helper":called.add(tx["local_ordinal"])
    totals["direct_calls"]+=1;relation="same-call-target"
    if helper:totals["helper_calls"]+=1
   elif x["kind"]in(2,3):
    need(y["kind"]in(2,3)and x["target_index"]==y["target_index"],"branch reaches exactly the same decoded instruction index")
    if x["kind"]==y["kind"]:
     width=1 if x["kind"]==3 else 4
     need(x["raw"][:-width]==y["raw"][:-width],"same exact condition/opcode for unchanged branch width")
     relation="same-branch-target"
    else:
     need(not helper and x["kind"]==2 and y["kind"]==3,"only original HIA body branch shrinks")
     kind,n=exact_rel8_equivalence(x["raw"],y["raw"]);saved+=n;shorts[kind]+=1;replacements+=1
     totals["rel8_replacements"]+=1;totals["short_"+kind+"_replacements"]+=1;totals["branch_bytes_saved"]+=n;relation="same-"+kind+"-target-rel32-to-rel8"
    target=x["target_index"];branches+=1;totals["branches"]+=1
   else:
    need(x["raw"]==y["raw"],"every non-call/non-branch instruction is byte-identical; no other encoding optimization admitted")
   proof.add([fkey,i,x["offset"],y["offset"],x["raw"].hex(),y["raw"].hex(),relation,target])
  need(a["size"]-b["size"]==saved==3*shorts["jmp"]+4*shorts["je"],"every function byte reduction accounted by exact JMP/JE branch substitutions")
  if not helper:need(called==set(a["calls_from_source"]),"all machine call edges exactly equal full original source call matrix");totals["defined_functions"]+=1
  else:totals["helper_instructions"]+=len(A)
  totals["instructions"]+=len(A)
  row=dict(id=fkey,helper=helper,instructions=len(A),rel8_replacements=replacements,short_jmp=shorts["jmp"],short_je=shorts["je"],branch_bytes_saved=saved,branches=branches,calls=calls,old_extent=[a["offset"],a["size"]],new_extent=[b["offset"],b["size"]],frame=a["decoded_frame"]);function_rows.append(row)
  graph[fkey]=dict(id=fkey,view=old,record=a,helper=helper,edges=edges,summary=row)
 need(consumed[0]==set(old["relocations"])and consumed[1]==set(new["relocations"]),"each complete relocation consumed exactly once by a matched actual call")
 need(len(old["text"])-len(new["text"])==totals["branch_bytes_saved"],"complete executable section length relation")
 return dict(name=old["name"],old_object=pin(old["raw"]),new_object=pin(new["raw"]),old_text=pin(old["text"]),new_text=pin(new["text"]),counts=totals,functions=function_rows)
def check_RCX_code_address_nonobservability(graph,decoder,proof):
 """The only PC-exposing admitted instruction is pinned helper SYSCALL; track its RCX clobber."""
 pending={key:len(v["edges"])for key,v in graph.items()};parents={}
 for key,node in graph.items():
  for target in node["edges"]:
   need(target in graph,"every actual machine call target has a complete defined body")
   parents.setdefault(target,set()).add(key)
 ready=[key for key,n in pending.items()if not n];done={}
 while ready:
  key=ready.pop();node=graph[key];rows=decoded_function(node["view"],node["record"],decoder,node["helper"])
  callmap={x["index"]:x["old"]["global_id"]for x in node["summary"]["calls"]}
  states=[-1]*len(rows);states[0]=1;work=[0];entry_required=False;returns=0;reachable=set();observations=[]
  while work:
   i=work.pop();r=rows[i];state=states[i];reachable.add(i);o=r["operands"]
   if r["kind"]==1:
    target=callmap[i];callee=done[target]
    if callee["reads_entry_RCX"]:
     need(not(state&2),"helper syscall PC escapes through a called function's RCX input: "+key+" -> "+target)
     if state&1:entry_required=True
    state=(state if callee["returned_RCX_dependencies"]&1 else 0)|(callee["returned_RCX_dependencies"]&2)
   elif r["kind"]==5:
    need(node["helper"]and r["raw"]==b"\x0f\x05","only exact original helper syscall exposes a PC")
    state=2
   else:
    if 1 in o["reads"]:
     need(not(state&2),"helper syscall PC is read as data: "+key+" instruction "+str(i))
     if state&1:entry_required=True
    if 1 in o["full_writes"]:state=0
   op=o["opcode"]
   if op==0xc3:
    returns|=state;continue
   if op==0x0f and o["second"]==0x0b:continue
   if r["kind"]in(2,3):
    successors=[r["target_index"]]
    if op not in(0xe9,0xeb):successors.append(i+1)
   else:successors=[i+1]
   for target in successors:
    need(0<=target<len(rows),"no machine fallthrough outside complete body")
    updated=state if states[target]<0 else states[target]|state
    if updated!=states[target]:states[target]=updated;work.append(target)
  result=dict(id=key,reads_entry_RCX=entry_required,returned_RCX_dependencies=returns,dependency_bits=dict(equal_if_original_RCX_equal=1,relocated_helper_syscall_PC=2),reachable_instructions=len(reachable),all_instructions=len(rows),complete_instruction_states=states,actual_machine_calls=sorted(node["edges"]))
  done[key]=result;proof.add(dict(kind="RCX-code-address-dataflow",**result))
  for parent in parents.get(key,()):
   pending[parent]-=1
   if not pending[parent]:ready.append(parent)
 need(len(done)==len(graph),"complete actual machine graph topological closure")
 return dict(functions=len(done),entry_RCX_used=sum(x["reads_entry_RCX"]for x in done.values()),returns_code_address_RCX=sum(bool(x["returned_RCX_dependencies"]&2)for x in done.values()),all_reachable_RCX_reads_checked=True,scope="Original ABI: ordinary data buffers exclude saved return-address/control-stack words. All direct frame accesses checked; every admitted helper syscall PC is either overwritten or unused before return/caller read.")
def linked_image(side,cold,views,build,image,providers,proof):
 need(4096<=len(image)<=LIMITS["image_bytes"]and len(image)%4096==0,"complete original image/page cap")
 h=struct.unpack_from("<16sHHIQQQIHHHHHH",image)
 need(h[0]==b"\x7fELF\x02\x01\x01"+bytes(9)and h[1:4]==(2,62,1)and h[5:]==(64,0,0,64,56,2,0,0,0),"entire original executable ELF header")
 ph=struct.unpack_from("<IIQQQQQQ",image,64);need(ph==(1,5,0,4194304,4194304,len(image),len(image),4096),"entire original RX program segment and file/memory extent")
 stack_ph=struct.unpack_from("<IIQQQQQQ",image,120);need(stack_ph==(1685382481,6,0,0,0,0,0,16),"complete original nonexecutable GNU-stack program header")
 need(h[4]==4194304+176,"exact original entry after both program headers")
 positions=[];cursor=4096
 for view in views:
  start=align(cursor,16);need(image[cursor:start]==bytes(start-cursor),"all inter-object executable alignment bytes are zero");positions.append(start);cursor=start+len(view["text"])
 need(align(cursor,4096)==len(image)and image[cursor:]==bytes(len(image)-cursor),"complete final executable-page padding")
 global_addresses={}
 for number,view in enumerate(views):
  for symbol in view["symbols"]:
   if not symbol["imported"]:
    need(symbol["name"]not in global_addresses,"unique actual linked export");global_addresses[symbol["name"]]=positions[number]+symbol["value"]
 local_rows=[];relocations=[]
 for number,view in enumerate(views):
  start=positions[number];patched=bytearray(view["text"])
  for off,rel in sorted(view["relocations"].items()):
   name=rel["name"];need(name in global_addresses,"resolved actual whole-image import");target=global_addresses[name];delta=target-(start+off+4);need(-(1<<31)<=delta<1<<31,"signed relative relocation range")
   struct.pack_into("<i",patched,off,delta)
   row=dict(side=side,unit=view["name"],object_operand=off,image_operand=start+off,actual_target_file_offset=target,target=providers[name]["id"],target_name=name,signed_rel32=delta,original_type=rel["type"],original_addend=rel["addend"]);relocations.append(row);proof.add(dict(kind="linked-relocation",**row))
  need(bytes(patched)==image[start:start+len(patched)],"every actual linked executable byte reconstructed from its complete object/relocations")
  local_rows.append(dict(name=view["name"],file_offset=start,text_bytes=len(patched),whole_linked_bytes=pin(bytes(patched)),complete_object=pin(view["raw"])))
 need(len(relocations)==sum(len(v["relocations"])for v in views),"all image relocation population")
 maximum,required=build["stack"]["maximum_path_bytes"],build["stack"]["required_stack_bytes"]
 need(required==maximum+4096 and required<=8388608 and maximum<=8384512,"original exact stack/8MiB guard")
 rounded=align(required,4096);need(struct.unpack_from("<Q",image,372)[0]==required,"actual embedded whole-stack required size")
 for at,value in((248,rounded+8192),(305,rounded+8192),(317,rounded),(353,rounded+4096)):need(struct.unpack_from("<I",image,at)[0]==value,"each original guarded-stack allocation immediate")
 calls=[]
 for name,off in(("step",875),("close",1357)):
  need(image[off-1]==0xe8 and name in global_addresses,"original startup direct entry call")
  delta=struct.unpack_from("<i",image,off)[0];target=off+4+delta
  need(target==global_addresses[name]and image[target:target+4]==b"\x55\x48\x89\xe5","actual startup calls correct named whole-image function")
  calls.append(dict(name=name,operand=off,target=providers[name]["id"],file_offset=target,signed_rel32=delta))
 proof.add(dict(kind="whole-linked-image",side=side,image=pin(image),complete_header=pin(image[:4096]),units=local_rows,startup_calls=calls,code_end=cursor,final_zero_padding=len(image)-cursor,stack=build["stack"],relocations=len(relocations)))
 return dict(side=side,image=pin(image),header=pin(image[:4096]),units=local_rows,relocations=relocations,startup_calls=calls,code_end=cursor,final_zero_padding=len(image)-cursor,stack=build["stack"])
def header_relation(old_image,new_image,old_link,new_link,proof):
 before=old_image[:4096];after=new_image[:4096];made=bytearray(before);edits=[]
 for off,width,value in((96,8,len(new_image)),(104,8,len(new_image))):
  original=bytes(made[off:off+width]);replacement=int(value).to_bytes(width,"little");made[off:off+width]=replacement;edits.append(dict(offset=off,before_hex=original.hex(),after_hex=replacement.hex(),role="program-segment-extent"))
 for before_call,after_call in zip(old_link["startup_calls"],new_link["startup_calls"]):
  need(before_call["name"]==after_call["name"]and before_call["operand"]==after_call["operand"]and before_call["target"]==after_call["target"],"original startup target names/entry instruction preserved")
  off=after_call["operand"];original=bytes(made[off:off+4]);replacement=struct.pack("<i",after_call["signed_rel32"]);made[off:off+4]=replacement;edits.append(dict(offset=off,before_hex=original.hex(),after_hex=replacement.hex(),role=after_call["name"]))
 need(bytes(made)==after,"all4096 startup bytes unchanged except exact image extents and two corresponding direct-call rel32 values")
 for edit in reversed(edits):
  off=edit["offset"];expected=bytes.fromhex(edit["after_hex"]);need(bytes(made[off:off+len(expected)])==expected,"unique header inverse bytes");made[off:off+len(expected)]=bytes.fromhex(edit["before_hex"])
 need(bytes(made)==before,"whole4096 header inverse")
 row=dict(schema="heptatorch.mov32.full-header-code-layout-relation.v1",before=pin(before),after=pin(after),whole_before_hex=before.hex(),whole_after_hex=after.hex(),edits=edits,entire_other_header_bytes_equal=True,all64_stack_same=old_link["stack"]==new_link["stack"],header_HIA_model_rerun=False,authority="Whole fixed old actual image and independent complete two-image relocation/layout relation; not a new HIA emitter-model execution.")
 proof.add(dict(kind="complete-header-relation",**row));return row

COUNTS=dict(functions=4715,blocks=45700,instructions=217090,units_planned=64)
def bind_side(side,cold,report_path,builder,inspector,author,proof):
 report_raw=read(report_path,FIXED[side]["report"]);S=parse(report_raw);build_raw=read(cold/"build.json",FIXED[side]["build"]);J=parse(build_raw)
 need(S["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and S["exit_code"]==0 and S["stdout_EOF"]is True and S["stderr_EOF"]is True and S["whole_inputs_after_equal"]is True,"complete original actual build terminal")
 need(S["original14_limits"]==LIMITS and S["original_wall_seconds"]==600 and S["original_per_tool_wall_seconds"]==120 and S["requested_memory_bytes"]==4294967296 and S["elapsed_seconds"]<=600,"all original65 resource declarations/actual elapsed")
 need(S["aggregate_cgroup_enforced"]is False and S["hard_resource_qualification"]is False and S["native_application_executed"]is False and S["whole_machine_readback"]is False,"preserve original local diagnostic scope")
 need(identity(S["source"])==dict(bytes=RUNTIME[0],sha256=RUNTIME[1])and identity(S["build"])==identity(pin(build_raw))and mapped_original_role(side,Path(S["build"]["path"]))==cold/"build.json","actual complete source/build authority")
 observed_map=S["whole_inputs_before"];need(type(observed_map)is dict and len(observed_map)==116 and all(key==row["path"]for key,row in observed_map.items()),"entire actual116 keyed physical input roles");observed_inputs=list(observed_map.values())
 for row in observed_inputs:
  current=mapped_original_role(side,Path(row["path"]));read(current,(row["bytes"],row["sha256"]))
  if side=="new":
   p=physical(current);need([p[k]for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]==row["physical_fields"],"new actual compiler input keeps its original observed physical identity")
 candidates=[row for row in observed_inputs if row["path"].endswith("/PROFILE.json")];need(len(candidates)==1,"one actual complete package profile")
 profile_path=mapped_original_role(side,Path(candidates[0]["path"]));package=profile_path.parent;profile=parse(read(profile_path,(candidates[0]["bytes"],candidates[0]["sha256"])))
 need(strict(profile["original14_limits"],LIMITS)and strict(profile["source_counts"],COUNTS),"complete fixed source profile/caps")
 need(profile["original_supervised_gate"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)and profile["original_tool_calls"]==dict(compiler=64,linker=1,per_call_timeout_seconds=120),"original4GiB/600/120 gate declarations")
 need(profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False,"no inherited source/application qualification")
 files=dict(profile["files"])
 for role in("builder","stack_inspector"):
  r=profile[role];expected=identity(r);need(r["path"]not in files or files[r["path"]]==expected,"unique source role");files[r["path"]]=expected
 need(len(files)==112 and {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(files)|{"PROFILE.json"},"complete exact physical113 package")
 package_rows={}
 for rel,want in sorted(files.items()):
  path=builder.relative(package,rel);raw=read(path,(want["bytes"],want["sha256"]));package_rows[rel]=dict(path=str(path),content=pin(raw))
 manifest_path=builder.relative(package,profile["source_manifest"]);manifest_raw=read(manifest_path,MANIFEST);manifest=parse(manifest_raw);source_root=manifest_path.parent
 build_inputs={str(mapped_original_role(side,Path(p))):row for p,row in J["inputs"].items()};need(len(J["inputs"])==len(build_inputs)==70,"original complete70 builder inputs and unambiguous current mapping")
 for path,row in build_inputs.items():read(Path(path),(row["bytes"],row["sha256"]))
 need(J["schema"]=="heptatorch.complete-runtime-build.v1"and J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["limits"]==LIMITS and J["all_inputs_unchanged"]is True and J["objects_reused"]is False and J["link_exit"]==0,"entire actual fresh65 build")
 need(all(type(J[k])is int and J[k]==v for k,v in COUNTS.items())and J["complete_core_bodies_matched"]==4715,"all original complete source populations")
 need(J["source_sha256"]==RUNTIME[1]and J["manifest_sha256"]==MANIFEST[1]and J["compiler_sha256"]==FIXED[side]["compiler"][1]and J["linker_sha256"]==LINKER[1]and J["stack_inspector_sha256"]==DEPENDENCIES["ORIGINAL_STACK_INSPECTOR.py"][1],"whole fixed actual build tool/source identities")
 need(J["result_executable_executed"]is False and J["runtime_qualified"]is False and J["torch_executed"]is False and J["full_pytorch_rewrite_complete"]is False,"preserve original build scope")
 need(strict(S["products"]["actual_tool_processes"],J["processes"])and len(J["processes"])==65 and len(J["units"])==64 and len(S["products"]["objects"])==64,"all65 original child records preserved")
 def bound(path,expected=None):
  need(str(path)in build_inputs,"source check reads only actual bound original70");row=build_inputs[str(path)]
  if expected is not None:need(expected==row["sha256"],"exact manifest input identity")
  return read(path,(row["bytes"],row["sha256"]))
 runtime,checked_units,summary=builder.check_sources(manifest,source_root,bound)
 need(pin(runtime)["sha256"]==RUNTIME[1]and len(runtime)==RUNTIME[0]and all(J[k]==v for k,v in summary.items()),"entire original full-runtime/source/import/ABI/DAG check")
 need(read(cold/"runtime.hepta",RUNTIME)==runtime and read(cold/"manifest.json",MANIFEST)==manifest_raw,"full original cold source snapshots")
 read(cold/"toolchain/stack-module-compiler",FIXED[side]["compiler"]);read(cold/"toolchain/stack-linker-session",LINKER)
 views=[];object_bytes=[];process_bindings=[];import_occurrences=0
 for i,((entry,source,parsed),unit,proc,product)in enumerate(zip(checked_units,J["units"],J["processes"][:64],S["products"]["objects"])):
  name=entry["name"];need(name==unit["name"]==proc["name"]==product["name"],"whole original unit order")
  need(read(cold/(name+".hepta"),(len(source),pin(source)["sha256"]))==source and unit["source_sha256"]==pin(source)["sha256"],"entire actual cold/source compiler input")
  need(all(parsed[k]==unit[k]for k in("functions","blocks","instructions")),"original14 source gate/counts per unit")
  obj=read(cold/(name+".o"),(unit["object_bytes"],unit["object_sha256"]));error=read(cold/(name+".stderr"),(proc["stderr_bytes"],proc["stderr_sha256"]))
  need(proc["started"]is True and type(proc["exit_code"])is int and proc["exit_code"]==0 and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True and proc["elapsed_seconds"]<=120 and not proc.get("timed_out",False),"complete original compiler terminal and per-tool bound")
  need(proc["input_bytes"]==len(source)and proc["input_sha256"]==pin(source)["sha256"]and proc["stdout_bytes"]==len(obj)and proc["stdout_sha256"]==pin(obj)["sha256"]and not error and unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0,"every complete original compiler stream and EOF")
  need(identity(product["object"])==identity(pin(obj))and identity(product["source"])==identity(pin(source))and identity(product["stderr"])==identity(pin(error)),"whole actual product re-read")
  v=object_view(name,source,obj,inspector,author);v["parsed"]=parsed
  need([s["name"]for s in v["symbols"]if not s["imported"]]==parsed["exports"]and {s["name"]for s in v["symbols"]if s["imported"]}==set(parsed["imports"]),"whole actual exported/imported ABI name populations")
  for s in v["symbols"]:
   sig=parsed["signatures"][s["name"]];need(s["contract"][2]==len(sig[0])and s["contract"][3]==len(sig[1]),"each full source ABI parameter/result population")
  import_occurrences+=sum(target.decode()in parsed["imports"]for target in builder.CALL.findall(source))
  views.append(v);object_bytes.append(obj);process_bindings.append(dict(name=name,source=pin(source),object=pin(obj),stderr=pin(error),actual_process=proc))
  proof.add(dict(kind="complete-object-input",side=side,unit=name,source=pin(source),object=pin(obj),original_stack_inspector=v["view"],full_ABI3_interface_hex=v["interface"].hex(),whole_stack_header=v["stack_header"],whole_call_matrix_hex=v["stack_matrix"].hex()))
 budget=inspector.longest([v["view"]for v in views]);stack={k:v for k,v in budget.items()if k!="per_function_path_bytes"}
 need(stack==J["stack"]and stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and stack["required_stack_bytes"]<=LIMITS["stack_bytes"],"all original complete64 source/machine stack longest path")
 link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in object_bytes)
 need(read(cold/"link.request.bin",(len(link),pin(link)["sha256"]))==link and len(link)<=LIMITS["link_bytes"],"complete original64 actual linker request reproduced")
 image=read(cold/"heptatorch",FIXED[side]["image"]);lp=J["processes"][-1];le=read(cold/"link.stderr",(lp["stderr_bytes"],lp["stderr_sha256"]))
 need(lp["name"]=="link"and lp["started"]is True and type(lp["exit_code"])is int and lp["exit_code"]==0 and lp["stdout_EOF"]is True and lp["stderr_EOF"]is True and lp["elapsed_seconds"]<=120 and not lp.get("timed_out",False),"complete original actual linker terminal")
 need(lp["input_bytes"]==len(link)and lp["input_sha256"]==pin(link)["sha256"]and lp["stdout_bytes"]==len(image)and lp["stdout_sha256"]==pin(image)["sha256"]and J["native_bytes"]==len(image)and J["native_sha256"]==pin(image)["sha256"]and not le,"whole actual linker input/image/stderr")
 need(identity(S["products"]["image"])==identity(pin(image))and identity(S["products"]["link_request"])==identity(pin(link)),"whole original actual product roles")
 proof.add(dict(kind="entire-source-and-native65-binding",side=side,source_summary=summary,profile=pin(read(profile_path)),package=package_rows,build=pin(build_raw),report=pin(report_raw),stack=budget,imported_call_occurrences=import_occurrences,actual_processes=process_bindings,link_process=lp,link_payload=pin(link),image=pin(image),original14=LIMITS,application_executed=False))
 return dict(side=side,cold=cold,build=J,report=S,profile=profile,profile_path=profile_path,package=package_rows,views=views,image=image,stack=budget,source_summary=summary,import_occurrences=import_occurrences)
def timeout(signum,frame):raise TimeoutError("original600-second complete machine relation bound")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("old-cold","new-cold","old-report","new-report","actual-pair-binding","new-machine-report","new-machine-terminal","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated original assertion-enabled Python")
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0));need(resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1),"original unlimited CPU policy")
 os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.signal(signal.SIGALRM,timeout);signal.alarm(600)
 start,cpu=time.monotonic(),time.process_time();deadline=start+600;proof=None
 report=dict(schema="heptatorch.rel8v2.exact-3c6.complete-paired-native64-machine-relation.v1",status="FAIL",native_executed=False,compiler_executed=False,linker_executed=False,Torch_executed=False,source_VM_executed=False,whole_frontend_qualification=False,full_Owner_qualification=False,global_qualification=False,aggregate_cgroup_qualification=False,original14_limits=LIMITS,limits=dict(wall_seconds=600,CPU_seconds=None,AS=4294967296,nice=19),completed_units=0)
 try:
  controls=Path(__file__).parent;raws={name:read(controls/name,want)for name,want in DEPENDENCIES.items()};read(Path(__file__))
  inspector=mod(raws["ORIGINAL_STACK_INSPECTOR.py"],controls/"ORIGINAL_STACK_INSPECTOR.py","fixed_original_stack_inspector")
  builder=mod(raws["ORIGINAL_COMPLETE_BUILDER.py"],controls/"ORIGINAL_COMPLETE_BUILDER.py","fixed_original_complete_builder")
  need(builder.LIMITS==LIMITS,"all14 original source gate caps")
  decoder=fixed_functions(raws["ORIGINAL_ABI3_DECODER.txt"],controls/"ORIGINAL_ABI3_DECODER.txt",("stack_modrm_size","stack_instruction"),dict(readbuf=bytes,u64=int,byte=lambda b,i:b[i]))
  author=fixed_functions(raws["ORIGINAL_TOOL_LINKER_AUTHORING.txt"],controls/"ORIGINAL_TOOL_LINKER_AUTHORING.txt",("module_signature_valid","stack_helper_bytes"),dict(readbuf=bytes,u64=int,uint=bounded_uint))
  sys.addaudithook(forbidden);proof=Proof(a.output/"COMPLETE_INSTRUCTION_RELATION.jsonl.gz")
  proof.add(dict(kind="fixed-authority",controller=pin(Path(__file__).read_bytes()),dependencies={name:pin(raw)for name,raw in raws.items()},decoder_scope="Both whole fixed original decoder functions unchanged; exact0F05 only in wholly pinned helper bytes.",machine_contract="x86-64 identical JMP/JE conditions and instruction-index targets; only rel32 to signed rel8, every other non-call instruction byte unchanged, original call ABI and no arbitrary code-as-data/control-stack alias contract",original14=LIMITS))
  pair_binding=bind_actual_pair_and_current_machine(a.actual_pair_binding,a.new_machine_report,a.new_machine_terminal,a.old_cold,a.new_cold,proof)
  old=bind_side("old",a.old_cold,a.old_report,builder,inspector,author,proof);new=bind_side("new",a.new_cold,a.new_report,builder,inspector,author,proof)
  old_profile_raw=read(old["profile_path"]);new_profile_raw=read(new["profile_path"])
  px=parse(old_profile_raw);py=parse(new_profile_raw)
  need(identity(px["toolchain"]["compiler"])==dict(bytes=FIXED["old"]["compiler"][0],sha256=FIXED["old"]["compiler"][1]) and identity(py["toolchain"]["compiler"])==dict(bytes=FIXED["new"]["compiler"][0],sha256=FIXED["new"]["compiler"][1]),"both complete profile compiler identities")
  del px["toolchain"]["compiler"];del py["toolchain"]["compiler"];del px["builder"]["sha256"];del py["builder"]["sha256"]
  need(strict(px,py),"entire profile equal except exact compiler and active-builder digest bindings")
  proof.add(dict(kind="whole-profile-two-field-inverse",old=pin(old_profile_raw),new=pin(new_profile_raw),before_complete_utf8=old_profile_raw.decode(),after_complete_utf8=new_profile_raw.decode(),only_changed_fields=["toolchain.compiler","builder.sha256"]))
  need(old["source_summary"]==new["source_summary"]and old["stack"]==new["stack"]and old["import_occurrences"]==new["import_occurrences"],"complete source/counts/call-DAG/stack equality")
  need(set(old["package"])==set(new["package"]),"entire same source package member set")
  changed=[]
  for rel in old["package"]:
   x=read(Path(old["package"][rel]["path"]));y=read(Path(new["package"][rel]["path"]))
   if x!=y:
    need(rel==old["profile"]["builder"]["path"]==new["profile"]["builder"]["path"],"only active builder differs among112 nonprofile members")
    before=b'COMPILER = "'+FIXED["old"]["compiler"][1].encode()+b'"\n';after=b'COMPILER = "'+FIXED["new"]["compiler"][1].encode()+b'"\n'
    need(x.count(before)==y.count(after)==1 and x.replace(before,after)==y and y.replace(after,before)==x,"whole compiler-binding-only active builder inverse");changed.append(rel)
    proof.add(dict(kind="complete-active-builder-inverse",member=rel,before=pin(x),after=pin(y),whole_before=x.decode(),whole_after=y.decode(),edit_before=before.decode(),edit_after=after.decode()))
  need(changed==[old["profile"]["builder"]["path"]],"one exact active builder identity edit")
  providers={}
  for view in old["views"]:
   for s in view["symbols"]:
    if not s["imported"]:
     need(s["name"]not in providers,"one complete whole-program provider");providers[s["name"]]=dict(id=view["name"]+"/"+s["name"],view=view,name=s["name"],ordinal=s["function_ordinal"],contract=s["contract"])
  for side in(old,new):
   for view in side["views"]:
    for s in view["symbols"]:
     if s["imported"]:
      need(s["name"]in providers and s["contract"][2:24]==providers[s["name"]]["contract"][2:24],"entire imported parameter/result/effect contract matches fixed actual provider")
  graph={};units=[];totals={}
  for x,y in zip(old["views"],new["views"]):
   need(x["name"]==y["name"],"full64 pairing order");u=compare_unit(x,y,decoder,providers,proof,graph);units.append(u);report["completed_units"]=len(units)
   for k,v in u["counts"].items():totals[k]=totals.get(k,0)+v
   print(json.dumps(dict(stage="paired-unit",unit=x["name"],completed=len(units),instructions=u["counts"]["instructions"],rel8=u["counts"]["rel8_replacements"])),flush=True)
  need(len(units)==64 and totals["rel8_replacements"]>0,"complete actual64 and nonempty exact branch transformation")
  rcx=check_RCX_code_address_nonobservability(graph,decoder,proof)
  old_link=linked_image("old",a.old_cold,old["views"],old["build"],old["image"],providers,proof)
  new_link=linked_image("new",a.new_cold,new["views"],new["build"],new["image"],providers,proof)
  header=header_relation(old["image"],new["image"],old_link,new_link,proof);header_pin=put(a.output/"COMPLETE_HEADER_RELATION.json",encode(header))
  source_relation=dict(old_profile=pin(read(old["profile_path"])),new_profile=pin(read(new["profile_path"])),summary=old["source_summary"],all112_nonprofile_roles_compared=True,only_changed_nonprofile_members=changed,all64_HIA_source_bytes_equal=True,all14_caps=LIMITS)
  source_pin=put(a.output/"COMPLETE_SOURCE_PAIR_BINDING.json",encode(source_relation));units_pin=put(a.output/"COMPLETE_ALL64_FUNCTION_RELATIONS.json",encode(units))
  linked_pin=put(a.output/"COMPLETE_LINKED_IMAGES.json",encode(dict(old=old_link,new=new_link)))
  for row in list(WATCH.values()):read(Path(row["path"]),(row["content"]["bytes"],row["content"]["sha256"]))
  proof_stats=proof.finish();proof=None;proof_path=a.output/"COMPLETE_INSTRUCTION_RELATION.jsonl.gz"
  sha=hashlib.sha256();length=lines=0
  with gzip.open(proof_path,"rb")as f:
   while True:
    raw=f.read(1048576)
    if not raw:break
    sha.update(raw);length+=len(raw);lines+=raw.count(b"\n")
  need(dict(decoded_bytes=length,decoded_sha256=sha.hexdigest(),lines=lines)==proof_stats,"complete proof gzip CRC, EOF and decoded-byte identity")
  proof_pin=pin(proof_path.read_bytes());need(time.monotonic()<=deadline,"original600-second entire evidence and input readback")
  report.update(status="PASS_COMPLETE_PAIRED_REL8_OBJECT_AND_IMAGE_RELATION_ONLY",actual_old_and_new_machine_binding=pair_binding,source_summary=old["source_summary"],all64_source_imported_call_occurrences=old["import_occurrences"],all64_source_and_typed_ABI_calls=True,all128_objects_whole_read=True,all_instructions_compared=True,all_function_symbols_relocations_compared=True,all64_call_matrices_recomputed=True,full_two_image_bytes_reconstructed=True,all14_limits_unchanged=True,original_stack=old["stack"],counts=totals,old_image=pin(old["image"]),new_image=pin(new["image"]),image_saved_bytes=len(old["image"])-len(new["image"]),new_image_headroom=LIMITS["image_bytes"]-len(new["image"]),RCX_code_address_scope=rcx,complete_proof=proof_pin,proof_decoded=proof_stats,full_header_relation=header_pin,full_source_relation=source_pin,full_function_relations=units_pin,full_linked_image_relations=linked_pin,all_current_input_physical_versions_unchanged=True,application_result_inherited=False)
 except BaseException as e:
  report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if proof is not None:
   try:report["partial_proof_only"]=proof.finish();report["partial_proof_pin"]=pin((a.output/"COMPLETE_INSTRUCTION_RELATION.jsonl.gz").read_bytes())
   except BaseException as e:report["partial_proof_capture_error"]=dict(type=type(e).__name__,message=str(e))
  signal.alarm(0)
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,watched_inputs=list(WATCH.values()),observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0),proc_cgroup=Path("/proc/self/cgroup").read_text(),cgroup_directory_present=Path("/sys/fs/cgroup").exists())
 if report["status"].startswith("PASS_")and report["wall_seconds"]>600:report["status"]="FAIL_OBSERVED_ORIGINAL_MACHINE_RESOURCE_BOUND"
 raw=encode(report);put(a.output/"REPORT.json",raw);print(json.dumps({k:report.get(k)for k in("status","completed_units","counts","CPU_seconds","wall_seconds","complete_proof","failure")}),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
