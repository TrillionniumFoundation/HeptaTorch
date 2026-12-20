"""Fresh recovery replay: pinned source/byte/zero-contract binding, no native compiler/app execution."""
import argparse,ast,hashlib,importlib.util,json,os,re,stat,struct,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p,'ordinary stable input')
 b=p.read_bytes();need(ident(s)==ident(p.lstat()),'stable complete read');return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'complete output readback')
def snap(paths):return[dict(path=str(p),physical=ident(p.lstat()),**pin(read(p)))for p in paths]
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.fork','os.posix_spawn'))or event=='os.system':raise RuntimeError('no native execution during contract replay')
 if event=='import'and(args[0]=='torch'or args[0].startswith('torch.')):raise RuntimeError('no Torch oracle')

EXPECTED='''
calloc.mov_rr('rax','rdi');calloc.mul('rsi')
calloc.test('rdx','rdx');calloc.jcc('ne','failed')
calloc.test('rax','rax');calloc.jcc('e','failed')
calloc.alu_imm('add','rax',16);calloc.jcc('b','failed')
calloc.test('rax','rax');calloc.jcc('s','failed')
calloc.mov_rr('rsi','rax');calloc.mov_imm('rdi',0)
calloc.mov_imm('rdx',3);calloc.mov_imm('r10',34)
calloc.mov_imm('r8',-1);calloc.mov_imm('r9',0);calloc.mov_imm('rax',9)
calloc.emit(bytes.fromhex('0f05'))
calloc.mov_imm('rcx',(1<<64)-4095);calloc.cmp('rax','rcx');calloc.jcc('ae','failed')
calloc.store('rax',0,'rsi');calloc.alu_imm('add','rax',16);calloc.ret()
calloc.label('failed');calloc.xor('rax','rax');calloc.ret()
'''
def allocator_source(raw,Code):
 tree=ast.parse(raw)
 def assigns(n,name):return isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)
 start=next(i for i,n in enumerate(tree.body)if assigns(n,'calloc'))
 end=next(i for i,n in enumerate(tree.body[start+1:],start+1)if assigns(n,'free'))
 selected=tree.body[start:end]
 need(ast.dump(selected[0],include_attributes=False)==ast.dump(ast.parse('calloc=Code()').body[0],include_attributes=False),'exact deterministic encoder creation')
 need(ast.dump(ast.Module(body=selected[1:],type_ignores=[]),include_attributes=False)==ast.dump(ast.parse(EXPECTED),include_attributes=False),'exact allocator arithmetic, mmap flags, bounds, private header and return sequence')
 namespace={'Code':Code,'bytes':bytes}
 exec(compile(ast.Module(body=selected,type_ignores=[]),'<pinned-allocator-byte-authoring>','exec'),namespace)
 b,relocations=namespace['calloc'].finalize();need(not relocations,'closed allocator has no imported relocation');return b
def opcode(raw):
 calls=[n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='OpcodeSpec'and n.args and isinstance(n.args[0],ast.Constant)and n.args[0].value=='buffer.try_new']
 need(len(calls)==1,'one canonical try_new declaration');n=calls[0];kw={k.arg:ast.literal_eval(k.value)for k in n.keywords}
 need(ast.literal_eval(n.args[1])==('usize',)and ast.literal_eval(n.args[2])==('buffer','bool'),'exact try_new types')
 need(kw['semantic_rule']=='zeroed_byte_allocation_or_empty_owner_false','explicit zeroed success contract');return kw

def object_binding(source,raw,disassembly,calloc,free,inspector):
 report=inspector.inspect(source,raw);at=report['text_at']
 table=struct.unpack_from('<Q',raw,40)[0];length=struct.unpack_from('<IIQQQQIIQQ',raw,table+64)[5]
 end=max(r['offset']+r['size'] for r in report['records'] if not r['imported'])
 need(end+len(calloc)+len(free)==length,'exact full function and allocator text extent')
 need(raw[at+end:at+length]==calloc+free,'full allocator helper bytes in current owner object')
 rows=[];cursor=0
 for line in disassembly.decode().splitlines():
  m=re.fullmatch(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s+)+)\s*(.*)',line)
  if not m:continue
  offset=int(m[1],16);b=bytes.fromhex(m[2])
  need(offset==cursor and b==raw[at+offset:at+offset+len(b)],'complete gapless instruction bytes')
  rows.append(dict(offset=offset,bytes=len(b),hex=b.hex(),assembly=m[3]));cursor+=len(b)
 need(cursor==length,'every complete text byte was independently disassembled')
 calls=[]
 for row in rows:
  b=bytes.fromhex(row['hex'])
  if len(b)==5 and b[0]==0xe8 and row['offset']+5+int.from_bytes(b[1:],'little',signed=True)==end:
   fn=next(p for p in report['records'] if not p['imported'] and p['offset']<=row['offset']<p['offset']+p['size'])
   calls.append(dict(function=fn['name'],**row))
 need([(r['function'],r['offset']) for r in calls]==[('make_trial',185),('tensor_step',11753),('generator_step',15441),('generator_step',16311)],'all four current owner allocation calls')
 need(source.count(b' = buffer.try_new(')==4,'full owner source allocation instruction population')
 return dict(source_object_report=report,complete_decoded_instructions=rows,text_bytes=length,allocator_offset=end,allocation_calls=calls,allocator_instructions=[r for r in rows if end<=r['offset']<end+len(calloc)])

def run(out):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated assertions enabled')
 paths=sorted([p for p in (ROOT/'inputs').rglob('*')if p.is_file()]+[ROOT/'upstream-inputs.json',ROOT/'native-inputs.json',Path(__file__).resolve(),ROOT/'PROOF.md']+[p for p in (ROOT/'disassembly-v1').rglob('*')if p.is_file()])
 before=snap(paths);save(out/'inputs-before.json',enc(before));save(out/'executed-verifier.py',read(Path(__file__).resolve()))
 upstream=json.loads(read(ROOT/'upstream-inputs.json'));native=json.loads(read(ROOT/'native-inputs.json'))
 need(len(upstream['sources'])==9 and len(native)==5,'exact full input population')
 for row in upstream['sources']:
  b=read(ROOT/'inputs'/row['path']);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole upstream file pin')
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'complete upstream Git object')
 for row in native:
  p=ROOT/'inputs'/row['path'];b=read(p);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole native input pin');need(stat.S_IMODE(p.stat().st_mode)==row['mode'],'native mode retained')
 hepta=ROOT/'inputs/Hepta';ht=ROOT/'inputs/HeptaTorch';np=ROOT/'inputs/native'
 stack=json.loads(read(ht/'tools/stack_budget/profile.json'));owned=json.loads(read(ht/'tools/owned_modules/profile.json'));build=json.loads(read(np/'current-NG-build.json'))
 need(upstream['upstream_commit']==stack['upstream_commit']==owned['upstream_commit']=='f33d8da316de8fdf27b504371f1a5310997ff548','exact existing compiler source lineage')
 compiler=pin(read(np/'stack-module-compiler'))
 need(compiler==dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),'actual fixed compiler bytes')
 need(compiler['sha256']==stack['compiler']['executable_sha256']==build['compiler_sha256'],'compiler profile and complete current build binding')
 need(build['source_sha256']=='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3','current complete NG source')
 unit=next(x for x in build['units']if x['name']=='owners');source=read(np/'owners.hepta');raw=read(np/'owners.o')
 need(pin(source)['sha256']==unit['source_sha256'] and pin(raw)==dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']),'whole owner source/object match build')
 need(pin(read(np/'inspect_stack.py'))['sha256']==build['stack_inspector_sha256'],'existing inspector pin')
 op=opcode(read(hepta/'hepta/hia_opcodes.py'));Code=module(hepta/'hepta/hia_machine_x64.py','pinned_machine').Code
 authoring=read(ht/'tools/owned_modules/build_module_compiler.py');calloc=allocator_source(authoring,Code);helpers=owned['allocator']['helpers']
 need(pin(calloc)=={k:helpers['calloc'][k]for k in('bytes','sha256')} and calloc.hex()==helpers['calloc']['hex'],'all149 fresh allocator bytes')
 free=bytes.fromhex(helpers['free']['hex']);need(pin(free)==dict(bytes=47,sha256='04c281c9c08baa1b6dccb4578984ade361ff81e78ed3dd2e38ccb03daa4e2550'),'complete existing free helper')
 dis=read(ROOT/'disassembly-v1/stdout');terminal=json.loads(read(ROOT/'disassembly-v1/terminal.json'))
 need(terminal['exit_code']==0 and terminal['stdout']==pin(dis) and terminal['object']==pin(raw),'new actual disassembly input/output binding')
 need(read(ROOT/'disassembly-v1/stderr')==b'' and terminal['stderr']==pin(b''),'new disassembly stderr empty')
 binding=object_binding(source,raw,dis,calloc,free,module(np/'inspect_stack.py','pinned_inspector'))
 controls=[]
 for name,old,new in [('anonymous-mapping',"calloc.mov_imm('r10',34)","calloc.mov_imm('r10',2)"),('private-header-offset',"calloc.store('rax',0,'rsi')","calloc.store('rax',16,'rsi')"),('payload-offset',"calloc.alu_imm('add','rax',16);calloc.ret()","calloc.alu_imm('add','rax',8);calloc.ret()"),('syscall-number',"calloc.mov_imm('rax',9)","calloc.mov_imm('rax',11)")]:
  old=old.encode();new=new.encode();need(authoring.count(old)==1,'one exact semantic mutation site');changed=authoring.replace(old,new)
  save(out/'semantic-controls'/name/'build_module_compiler.py',changed)
  try:allocator_source(changed,Code)
  except ValueError as e:controls.append(dict(name=name,source=pin(changed),rejected=True,reason=str(e)))
  else:raise ValueError('accepted changed allocator semantic '+name)
 proof=dict(schema='heptatorch.pinned-zero-allocation-contract.v2',status='PASS_PINNED_ZERO_INITIALIZATION_CONTRACT_BINDING',opcode=op,compiler=compiler,current_NG_source=build['source_sha256'],owners_unit=unit,fresh_calloc=pin(calloc),object_binding=binding,semantic_controls=controls,
  mapping=dict(syscall=9,address_hint=0,protection=3,flags=34,fd=-1,offset=0),
  derivation=dict(success_domain='0<n and n+16<2^63',mapping_interval='[base,base+n+16)',private_store_interval='[base,base+8)',returned_payload_interval='[base+16,base+16+n)',private_store_payload_gap_bytes=8,conclusion='All returned payload bytes are initially zero on positive success; zero-size success has an empty payload.'),
  operating_system_contract=dict(url='https://man7.org/linux/man-pages/man2/mmap.2.html',required_semantics='Linux x86-64 anonymous private mmap initializes its new mapping to zero, using the documented syscall return convention.'),
  trust_boundary=['Canonical HIA opcode and existing admitted compiler profile','Pinned x86 encoder/instruction semantics and Linux syscall ABI','Existing full NG build provenance; no new compiler/application execution'],
  recovery=dict(identity='new physical restoration, new verifier and new actual disassembly',lost_old_physical_ledgers_restored=False,old_success_not_transferred=True),
  native_application_executed=False,native_compiler_executed=False,whole_ISA_correctness_reproved=False,global_owner_induction_proved=False,source33_admitted=False,default_runtime_promoted=False)
 save(out/'proof.json',enc(proof));after=snap(paths);save(out/'inputs-after.json',enc(after));need(before==after,'all complete immutable inputs unchanged')
 report=dict(status=proof['status'],proof=pin(enc(proof)),inputs_unchanged=True,semantic_controls=len(controls),instruction_bytes=binding['text_bytes'],new_physical_identity=True)
 save(out/'report.json',enc(report));return report

def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);out=a.parse_args().output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 try:print(json.dumps(run(out),sort_keys=True))
 except BaseException as e:
  save(out/'failure.json',enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
