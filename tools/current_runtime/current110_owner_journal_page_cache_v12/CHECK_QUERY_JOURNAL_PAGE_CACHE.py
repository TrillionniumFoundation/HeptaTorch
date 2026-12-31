"""Complete v8 guard/retry control tests with explicit primitive and query cuts.

HIA control flow is interpreted. This is not native qualification.
"""
import argparse, hashlib, importlib.util, json, re, struct, time, zlib
from pathlib import Path
def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
MASK=(1<<64)-1
HEADERS=[0,48,56,80,96,104,4016,4088,8192]
RUNTIME=dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6')
OLD=dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806')
NEW=dict(bytes=54448,sha256='2bbe1bdbe774acc0f1ea1d6804f9758c1d2ff42b8184ebf8352dbe68baaf1a0a')
class VM:
    def __init__(self,M,F,error=0,view=False,entry_cut=False,allocation_fail=False):
        self.M=M;self.F=F;self.error=error;self.view=view;self.entry_cut=entry_cut;self.allocation_fail=allocation_fail
        self.steps=0;self.calls=[];self.writes=[];self.reads=[];self.allocations=[];self.entry_inputs=[];self.named={}
    def physical(self,b,at):
        if at>>63:
            slots=struct.unpack_from('<Q',b,139264+16)[0]
            at=(139264+((552*slots+144)&MASK)+(at&((1<<63)-1)))&MASK
        return at
    def get(self,b,at,logical=True):
        p=self.physical(b,at) if logical else at
        need(0<=p and p+8<=len(b),'modeled word read within exact buffer')
        if id(b) in self.named:self.reads.append((self.named[id(b)],p,8))
        return struct.unpack_from('<Q',b,p)[0]
    def put(self,b,at,v,logical=True):
        p=self.physical(b,at) if logical else at
        need(0<=p and p+8<=len(b),'modeled word write within exact buffer')
        struct.pack_into('<Q',b,p,v&MASK)
        if id(b) in self.named:self.writes.append((self.named[id(b)],p,8))
    def run(self,name,args):
        self.calls.append(name)
        if name=='getw':return self.get(*args)
        if name=='getr':return self.get(*args,logical=False)
        if name=='putw':self.put(*args);return 0
        if name=='so_uget':return self.get(args[0],(139264+args[1])&MASK,logical=False)
        if name=='so_uput':self.put(args[0],(139264+args[1])&MASK,args[2],logical=False);return 0
        if name=='object_address':return self.physical(*args)
        if name=='dptr':return (self.get(args[0],4096+8*(args[1]>>8))+672*(args[1]&255))&MASK
        if name=='entry' and self.entry_cut:
            q,o,w,r=args;self.entry_inputs.append(dict(owner=pin(w),output=pin(o),scratch=pin(r)))
            seed=r[0]^o[0]
            for at in HEADERS:self.put(w,at,5000+at+seed)
            self.put(w,48,0);self.put(w,56,0)
            n=self.get(w,8)
            for i in range(1,n):self.put(w,self.run('dptr',[w,i])+32,seed+i)
            for i in range(64):o[i]=(seed+i*3)&255
            for i in range(len(r)):r[i]=(seed+i*7)&255
            self.put(o,24,self.error)
            return 64
        if name in ('native_f32_graph_external_owner_r46_v1','rankn_previous_public_node'):
            w=args[0]
            if self.error:self.put(w,0,self.error)
            if self.error==6:self.put(w,4016,777)
            return 1
        if name=='native_half_complex_owned_graph_type_admit_r47_v1':return True
        if name=='to_view_base_node':return 2
        f=self.F[name];bn=f['entry'];vals=args
        while True:
            b=f['blocks'][bn];need(len(vals)==len(b['params']),'VM complete parameter arity '+name+'/'+bn)
            env=dict(zip(b['params'],vals))
            for line in b['lines']:
                self.steps+=1;need(self.steps<20000000,'bounded full helper execution')
                if line.startswith('ret('):
                    a=[env[x]for x in line[4:-1].split(',')if x]
                    return a[0]if len(a)==1 else tuple(a)
                if line.startswith(('branch ','jump ')):
                    c,d=self.M.edges(line);bn,av=d[0 if c is None or env[c]else 1];vals=[env[x]for x in av];break
                lhs,op,av,meta=self.M.instruction(line);a=[env[x]for x in av]
                if op=='call':v=self.run(meta['function'],a)
                elif op=='buffer.len':v=len(a[0])
                elif op=='buffer.load':
                    need(0<=a[1]<len(a[0]),'whole byte load bounds');v=a[0][a[1]]
                    if id(a[0])in self.named:self.reads.append((self.named[id(a[0])],a[1],1))
                elif op=='buffer.store':
                    need(0<=a[1]<len(a[0]),'whole byte store bounds');a[0][a[1]]=a[2]&255;v=None
                    if id(a[0])in self.named:self.writes.append((self.named[id(a[0])],a[1],1))
                elif op=='buffer.fill_range':
                    need(0<=a[1] and 0<=a[2] and a[1]+a[2]<=len(a[0]),'complete fill bounds');a[0][a[1]:a[1]+a[2]]=bytes([a[3]&255])*a[2];v=None
                elif op=='buffer.copy_range':
                    dst,src,di,si,n=a;need(0<=di and 0<=si and 0<=n and di+n<=len(dst)and si+n<=len(src),'complete copy bounds')
                    copied=bytes(src[si:si+n]);dst[di:di+n]=copied;v=None
                    if id(src)in self.named:self.reads.append((self.named[id(src)],si,n))
                    if id(dst)in self.named:self.writes.append((self.named[id(dst)],di,n))
                elif op=='buffer.try_new':
                    fail=self.allocation_fail;self.allocation_fail=False
                    need(a[0]<=2<<20,'bounded fixture allocation');v=(bytearray(0 if fail else a[0]),not fail);self.allocations.append({'bytes':a[0],'success':not fail})
                elif op.startswith('borrow.'):v=a[0]
                elif op in ('loan.end','owner.drop'):v=None
                else:
                    v=self.M.value(op,a,meta);need(v is not None,'supported fixture instruction '+line)
                if len(lhs)==1:env[lhs[0]]=v
                else:need(isinstance(v,tuple)and len(v)==len(lhs),'multiple result arity');env.update(zip(lhs,v))
def request(action=2,handle=1):
    return bytearray(struct.pack('<12Q',3544421225466516552,1,96,1,96,handle,7,action,0,0,0,0))

def main():
    p=argparse.ArgumentParser();p.add_argument('--runtime',type=Path,required=True);p.add_argument('--old-owner',type=Path,required=True);p.add_argument('--new-owner',type=Path,required=True);p.add_argument('--output',type=Path,required=True);q=p.parse_args()
    need(not q.output.exists(),'fresh complete verification output');started=time.monotonic()
    raw=q.runtime.read_bytes();old=q.old_owner.read_bytes();new=q.new_owner.read_bytes()
    need(pin(raw)==RUNTIME and pin(old)==OLD and pin(new)==NEW,'all exact complete source identities')
    helper=Path(__file__).with_name('VERIFY_QUERY_JOURNAL_WRITESET.py');spec=importlib.util.spec_from_file_location('original_source_verifier',helper);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
    F=M.parse(raw.decode());OF={**F,**M.parse(old.decode())};NF={**F,**M.parse(new.decode())}
    need(len(F)==4470 and len(NF)==len(OF)+2,'original4470 and exactly two private helpers')
    for n in M.parse(old.decode()):
        if n!='step_impl':need(OF[n]['text']==NF[n]['text'],'every complete original Owner callable unchanged '+n)
    init=VM(M,F);size=init.run('object_size',[64,1048576]);base=bytearray(size)
    need(init.run('init_state',[base,64,1048576])==1 and init.run('state_header',[base])==0,'complete real init and header empty page admission')
    need(init.run('descriptor_page',[base,1])==1,'complete original descriptor storage allocation')
    init.put(base,8,4);need(init.run('state_header',[base])==0,'complete initialized live-page header')
    baseptr=init.get(base,4096);basehandle=init.get(base,6144)
    for i in (1,2,3):init.put(base,init.run('dptr',[base,i]),1)
    init.put(base,init.run('dptr',[base,2])+32,1)
    header_cases=[];fixture_cases=[]
    def run_fast(w,alloc_fail=False,error=7,entry_cut=True):
        o=bytearray((i*11+17)&255 for i in range(512));r=bytearray((i*13+31)&255 for i in range(5056));before=(bytes(w),bytes(o),bytes(r));v=VM(M,NF,error=error,entry_cut=entry_cut,allocation_fail=alloc_fail);v.named={id(w):'owner',id(o):'output',id(r):'scratch'}
        ans=v.run('owner_inspect_fast_query',[request(),o,w,r])
        return v,ans,before,(bytes(w),bytes(o),bytes(r))
    for label,limit,mode in [('ordinary',4,'one'),('empty-first',4,'empty'),('partial-empty',513,'hole'),('duplicate-pages',513,'duplicate'),('max-all-empty',65536,'empty'),('max-partial',65536,'one'),('max-duplicate-pages',65536,'duplicate')]:
        w=bytearray(base);init.put(w,8,limit)
        if mode=='empty':init.put(w,4096,0);init.put(w,6144,0)
        if mode=='duplicate':
            for i in range(256):init.put(w,4096+8*i,baseptr);init.put(w,6144+8*i,basehandle)
        need(init.run('state_header',[w])==0,'original full state_header admits fixture '+label)
        v,ans,before,after=run_fast(w,alloc_fail=mode in ('one','duplicate'))
        need(ans==(0,0) and before==after,'early fallback preserves whole Owner/output/rw '+label)
        need('entry'not in v.calls and not v.writes,'no entry/store before fast preconditions '+label)
        need(all(name=='owner'and off+length<=len(w)for name,off,length in v.reads),'all pre-entry reads in-bounds '+label)
        need(all(off<8192 or (139264<=off<139400) for name,off,length in v.reads),'pre-entry only fixed header/page-table/slot-count reads '+label)
        header_cases.append(dict(name=label,limit=limit,header_accepted=True,early_entry_calls=0,writes=0,allocations=v.allocations,whole_three_buffers_unchanged=True,preentry_reads=v.reads))
    w=bytearray(base);init.put(w,8,65536)
    for i in range(256):init.put(w,4096+8*i,baseptr);init.put(w,6144+8*i,basehandle)
    o=bytearray((i*5)&255 for i in range(512));r=bytearray((i*7)&255 for i in range(5056));b=bytearray(529472)
    before=(bytes(w),bytes(o),bytes(r));v=VM(M,NF)
    need(v.run('owner_inspect_journal_transfer',[w,o,r,b,65536,False])==1,'complete maximum journal save')
    for at in HEADERS:init.put(w,at,123456+at)
    for i in range(256):init.put(w,(baseptr+672*i+32)&MASK,i+37)
    o[:64]=b'\x91'*64;r[:]=b'\x73'*5056
    need(v.run('owner_inspect_journal_transfer',[w,o,r,b,65536,True])==1 and before==(bytes(w),bytes(o),bytes(r)),'max65536 aliases and full scratch/reply exact restoration')
    maximum=dict(descriptor_words=65535,pages=256,journal_bytes=len(b),interpreted_steps=v.steps,all_three_buffers_restore_exactly=True)
    # An adversarial entry cut writes all rw and all64 output bytes. The second
    # real transaction must receive the original three buffers byte-for-byte.
    for error in (3,5,6,7):
        results=[]
        for label,fs in [('original',OF),('candidate',NF)]:
            w=bytearray(base);o=bytearray((i*11+17)&255 for i in range(512));r=bytearray((i*13+31)&255 for i in range(5056));v=VM(M,fs,error=error,entry_cut=True)
            returned,count=v.run('step_impl',[request(),o,w,r]);results.append((bytes(returned),bytes(o),bytes(r),count,v))
        a,z=results;need(a[:4]==z[:4],'complete original step reply/scratch/Owner equality at error '+str(error))
        need(len(a[4].entry_inputs)==1 and len(z[4].entry_inputs)==2 and a[4].entry_inputs[0]==z[4].entry_inputs[0]==z[4].entry_inputs[1],'second full entry receives exact original all-three buffers')
        fixture_cases.append(dict(kind='adversarial-whole-entry-cut',error=error,returned=z[3],owner=pin(z[0]),output=pin(z[1]),scratch=pin(z[2]),original_entry_calls=1,candidate_entry_calls=2,complete_incoming_three_buffers_equal=True))
    allcalls=set()
    for action in (2,3):
        for error in (0,5,6,7):
            for family in (0,217,220):
                for view in (False,True):
                    res=[]
                    for label,fs in [('original',OF),('candidate',NF)]:
                        w=bytearray(base);init.put(w,4088,family)
                        if view:init.put(w,init.run('dptr',[w,1])+304,1);init.put(w,init.run('dptr',[w,1])+664,1)
                        o=bytearray((i*17+9)&255 for i in range(512));r=bytearray((i*19+23)&255 for i in range(5056));v=VM(M,fs,error=error,view=view);v.named={id(w):'owner',id(o):'output',id(r):'scratch'}
                        returned,n=v.run('step_impl',[request(action),o,w,r]);res.append((bytes(returned),bytes(o),bytes(r),n,v))
                    a,z=res;need(a[:4]==z[:4],'complete real wrapper equality '+str((action,error,family,view)))
                    need(all(not(name=='output'and off+length>64)for name,off,length in z[4].writes),'entire selected entry output write domain <=64')
                    need(z[1][64:]==bytes((i*17+9)&255 for i in range(64,512)),'complete reply tail unchanged')
                    if error==0:
                        calls=z[4].calls;need(calls.index('native_f32_owned_graph_query_r46_v1')<calls.index('finish_command')<calls.index('to_view_sync_requires'),'original query finish sync order')
                    allcalls.update(a[4].calls);allcalls.update(z[4].calls)
                    fixture_cases.append(dict(kind='complete-entry-with-explicit-root-cuts',action=action,error=error,family=family,view=view,returned=z[3],owner=pin(z[0]),output=pin(z[1]),scratch=pin(z[2]),all_three_buffers_equal=True,original_calls=a[4].calls,candidate_calls=z[4].calls))
    rejected=[]
    for n in range(96):
        w=bytearray(base);o=bytearray(512);r=bytearray(5056);v=VM(M,NF);before=(bytes(w),bytes(o),bytes(r));ans=v.run('owner_inspect_fast_query',[request()[:n],o,w,r]);need(ans==(0,0)and before==(bytes(w),bytes(o),bytes(r))and not v.writes and 'entry'not in v.calls,'all truncated request prefixes safely fallback');rejected.append(n)
    mutation_results=[]
    for label,previous,replacement in [('omit-scratch','  oj10_scratch_bytes:usize = const() {"value":5056}','  oj10_scratch_bytes:usize = const() {"value":0}'),('omit-reply','  oj10_reply_bytes:usize = const() {"value":64}','  oj10_reply_bytes:usize = const() {"value":0}')]:
        text=new.decode();need(text.count(previous)==1,'unique real negative mutation');mut={**F,**M.parse(text.replace(previous,replacement))}
        w=bytearray(base);o=bytearray((i*11+17)&255 for i in range(512));r=bytearray((i*13+31)&255 for i in range(5056));before=(bytes(w),bytes(o),bytes(r));v=VM(M,mut,error=7,entry_cut=True);v.run('owner_inspect_fast_query',[request(),o,w,r]);need(before!=(bytes(w),bytes(o),bytes(r)),'real removed-domain mutant detected');mutation_results.append(dict(name=label,detected=True))
    proof=dict(schema='heptatorch.query-journal.v8.complete-guard-retry-proof.v1',inputs=dict(runtime=RUNTIME,old=OLD,new=NEW),header_cases=header_cases,maximum=maximum,entry_cases=fixture_cases,truncated_prefixes=rejected,mutants=mutation_results,complete_executed_body_pins={n:pin(NF[n]['text'].encode())for n in sorted(allcalls)if n in NF},modeled_word_primitives=['getw','getr','putw','so_uget','so_uput','object_address','dptr'],explicit_query_root_cuts=['native_f32_graph_external_owner_r46_v1','rankn_previous_public_node','native_half_complex_owned_graph_type_admit_r47_v1','to_view_base_node'],native_qualification=None)
    pr=enc(proof);packed=zlib.compress(pr,9);d=zlib.decompressobj();need(d.decompress(packed)+d.flush()==pr and d.eof and not d.unused_data,'strict whole proof compression')
    q.output.mkdir();(q.output/'COMPLETE_PROOF.json.zlib').write_bytes(packed)
    report=dict(schema='heptatorch.query-journal.v8.control-verification.v1',status='PASS_EXPLICIT_SOURCE_AND_CUT_MODELS',header_admitted_edge_cases=len(header_cases),maximum=maximum,entry_cases=len(fixture_cases),whole_wrapper_cases=48,adversarial_scratch_cases=4,truncated_prefixes=len(rejected),actual_mutants_rejected=len(mutation_results),proof=dict(compressed=pin(packed),decoded=pin(pr)),elapsed_seconds=time.monotonic()-started,native_execution=None,original3043_qualification=None)
    (q.output/'REPORT.json').write_bytes(enc(report));need(q.runtime.read_bytes()==raw and q.old_owner.read_bytes()==old and q.new_owner.read_bytes()==new,'complete final input reads');print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
