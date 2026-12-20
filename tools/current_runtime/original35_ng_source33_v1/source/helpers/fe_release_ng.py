"""Current NG guards and owner-call order on the two original FE requests.

No tensors, native snapshots or numerical expected values are produced here.
All original full84-word/eight-table native assertions remain mandatory.
"""
import ast
import hashlib
import json
import re

SOURCE='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
PREVIOUS='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CANONICAL='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
GENERAL='6d230e2df25e04e32f76fb10fd0936ec9d220b60acda37c40b52a45633372312'

def need(ok,message):
    if not ok:raise ValueError('NG original FE release source: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def functions(raw):
    rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    result={r[1].decode():r[0]for r in rows};need(len(rows)==len(result),'entire unique function population');return result
def alias(body,name,old,old_name):
    before=('fn '+name+'(').encode();after=('fn '+old_name+'(').encode()
    need(body.count(before)==1 and body.replace(before,after,1)==old,'entire original body alias '+name)
    return dict(actual_sha256=sha(body),original_sha256=sha(old),only_declaration_renamed=True)

def owner_domain(owner_raw):
    need(sha(owner_raw)==GENERAL,'entire original general84 owner reader')
    text=owner_raw.decode();tree=ast.parse(text)
    verify=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='verify_snapshot')
    body=ast.get_source_segment(text,verify)
    obligations=(
      'need(1 <= h["next"] <= 65536 and h["keep"] < h["next"] and 0 <= h["incarnation"] <= MAX_U64,',
      'need(set(nodes) == {str(i) for i in range(1, h["next"])}, "node-index-coverage")',
      'gn = tensor(g, w(node, 392), "gradient-incarnation")',
      'need(w(node, 400) == grad_refs[i], "gradient-reference-count", node=i)',
      'need(0 < slots <= 65536 and slots & (slots - 1) == 0 and 0 < pool <= 1 << 30')
    need(all(body.count(x)==1 for x in obligations),'whole-owner range/reference obligations')
    return dict(whole_reader_sha256=sha(owner_raw),whole_verify_snapshot_sha256=sha(body.encode()),
       required_original_owner_predicates=list(obligations),
       prior_nonzero_gradient_targets='member of before live nodes, hence < before.next',
       new_FE_nodes='three fresh consecutive nodes, all gradient fields zero by full constructor contract',
       promotion_index='before.next+1; cannot equal any previous gradient target',
       current_complete_before_owner_predicate_still_required=True)

def domain_type(A,O,G,E):
    class Domain(E.Domain):
        summaries={}
        def __init__(self,family=0,dtype=0,public=0,owned=1,live=1):
            super().__init__(family=family,dtype=dtype,public=public,owned=owned,live=live)
            # Bounds come from the complete original owner, not larger VM limits.
            self.anchor=G.Symbol('before-next-minus-one',minimum=0,maximum=65532)
            self.base=G.add(self.anchor,1);self.node=G.add(self.anchor,2);self.next=G.add(self.anchor,4)
            self.extent=G.Symbol('allocated-extent-offset',minimum=0,maximum=(1<<30)-16)
            self.fields.update({16:G.add(self.extent,1<<63),64:self.node})
            self.tables[1][48]=self.node;self.tables[2][16]=self.extent
            self.headers={24:G.Symbol('idle-current-epoch',minimum=1),3992:0,4000:0,4008:0}
            self.effects=[];self.incoming_calls=0
        def getw(self,args):
            if args[0]==self.s and type(args[1])is int and args[1]in self.headers:return self.headers[args[1]]
            return super().getw(args)
        def write(self,args):
            s,p,v=args;need(s==self.s,'same release state')
            need(isinstance(p,G.Symbol)and p.name==self.p.name and p.offset in self.fields,'one complete descriptor field write')
            self.effects.append(('write',p.offset,v));self.fields[p.offset]=v;return 0
        def owners(self):
            def version(args):
                need(args==(self.s,self.handles[3]),'exact original Version handle');self.effects.append(('Version',self.handles[3]));return 0
            def storage(args):
                need(args==(self.s,self.handles[2]),'exact original Storage handle');self.effects.append(('Storage',self.handles[2]));return 0
            def tensor(args):
                need(args==(self.s,1,self.handles[1]),'exact original Tensor handle');self.effects.append(('Tensor',self.handles[1]));return 0
            return {'so_version_release':version,'so_storage_release':storage,'so_slot_drop':tensor,'putw':self.write}
        def vm(self,delegates=None,readers_extra=None,bodies=None):
            current=A if bodies is None else bodies
            readers={'dptr':self.dptr,'getw':self.getw,'so_uget':self.uget,'so_slot_lookup':self.slot}
            for name,proof in self.summaries.items():
                if name not in current:continue
                need(current[name]==A[name],'whole current/previous summarized function identity')
                def summary(args,proof=proof):
                    need(args==(self.s,self.node),'same completely proved read-only subdomain arguments')
                    need(self.fields==proof['fields']and self.tables==proof['tables']and self.headers==proof['headers'],'full84/owner/header subdomain unchanged before summary use')
                    return proof['value']
                readers[name]=summary
            readers.update(readers_extra or {});delegates=dict(delegates or {})
            forbidden={'putw','so_uput','atomic_uput','reply_error','terror'};domain=self
            class AuditVM(G.GuardVM):
                def __init__(self,*args,**kwargs):super().__init__(*args,**kwargs);self.stack=[]
                def run(self,name,arguments,**kwargs):
                    self.stack.append(name);domain.active_vm=self
                    try:return super().run(name,arguments,**kwargs)
                    finally:self.stack.pop()
            return AuditVM(current,readers=readers,delegates=delegates,inline=set(current)-set(readers)-set(delegates)-forbidden,max_steps=4096)
    return Domain

def incoming_proof(A,G,Domain):
    name='scanad3845_gradient_incoming';body=A[name];parsed,entry,blocks=G.parse(body)
    need(parsed==name and entry=='start'and set(blocks)=={'start','state','loop','row','owner','next','done','no'},'whole incoming scan CFG')
    back=b'  jump loop(next_s,next_node,next_refs,next_uid,next_limit,a49,next_count)\n'
    cut=b'  proof_result:u64 = call(next_s,next_node,next_refs,next_uid,next_limit,a49,next_count) {"function":"proof_backedge"}\n  ret(proof_result)\n'
    need(body.count(back)==1 and cut not in body,'unique exact incoming loop backedge')
    step=body.replace(back,cut,1);need(step.replace(cut,back,1)==body,'whole loop step inverse')
    need(blocks['loop'][1]==[
      '  a16:bool = compare.lt(loop_i,loop_limit)\n',
      '  branch a16 row(loop_s,loop_node,loop_refs,loop_uid,loop_limit,loop_i,loop_count) done(loop_refs,loop_count)\n'],'entire unchanged bound and exit')
    need(blocks['next'][1][:-1]==['  a48:u64 = const() {"value":1}\n','  a49:u64 = int.add.wrap(next_i,a48)\n'],'exact advancing variant')
    # a25 is consumed ONLY by equality with row_node. All nonmatching values
    # have identical source control/data effects. The original full pre-frame
    # owner and unchanged three constructors prove this nonmatching partition.
    uses=[line for _,lines in blocks.values()for line in lines if re.search(r'\ba25\b',line)]
    need(uses==['  a25:u64 = call(row_s,a24) {"function":"getw"}\n','  a26:bool = compare.eq(a25,row_node)\n'],'complete binding use-def equality quotient')
    records=[]
    for live in (0,1):
        for relation in ('zero','earlier-valid-target'):
            d=Domain();index=G.Symbol('arbitrary-scanned-index',minimum=1,maximum=65535)
            rp=G.Symbol('arbitrary-scanned-descriptor',minimum=1,maximum=G.U64_MAX-672)
            binding=0 if relation=='zero'else d.base
            state_args=(d.s,d.node,0,d.fields[320],d.next,index,0);calls=[]
            def dptr(args):need(args==(d.s,index),'same arbitrary source row');return rp
            def getw(args):
                need(args[0]==d.s and isinstance(args[1],G.Symbol)and args[1].name==rp.name,'read only arbitrary row')
                need(args[1].offset in(304,384),'only original live/binding fields in nonmatching partition')
                return live if args[1].offset==304 else binding
            def capture(args):
                expected=(d.s,d.node,0,d.fields[320],d.next,G.add(index,1),0)
                need(args==expected,'one increment and original state/target/refcount/uid/limit');calls.append(args);return args[5]
            vm=G.GuardVM({**A,name:step},readers={'dptr':dptr,'getw':getw},delegates={'proof_backedge':capture},max_steps=4096)
            got=vm.run(name,state_args,entry='row');need(got==G.add(index,1)and len(calls)==1,'complete induction step')
            records.append(dict(live=live,binding_partition=relation,evidence=vm.evidence()))
    d=Domain();initial=[]
    start_before=b'  jump loop(state_s,state_node,a8,a11,a13,a14,a15)\n'
    start_after=b'  proof_initial:u64 = call(state_s,state_node,a8,a11,a13,a14,a15) {"function":"proof_initial"}\n  ret(proof_initial)\n'
    need(body.count(start_before)==1 and start_after not in body,'exact whole scan initialization cutpoint')
    head=body.replace(start_before,start_after,1);need(head.replace(start_after,start_before,1)==body,'whole initialization inverse')
    def initial_call(args):
        need(args==(d.s,d.node,0,d.fields[320],d.next,1,0),'exact zero count and first1 initialization');initial.append(args);return 1
    vm=d.vm({'proof_initial':initial_call},bodies={**A,name:head});got=vm.run(name,(d.s,d.node));need(got==1 and len(initial)==1,'actual current gradient validator and initialization')
    exit_vm=G.GuardVM(A,max_steps=4096);out=exit_vm.run(name,(0,0),entry='done');need(out==1,'zero references equals completed zero count')
    return dict(whole_body_sha256=sha(body),whole_function_parsed=True,all_iteration_counts_proved_by_induction=True,
       invariant='1<=i<=next<=65536; refs=count=0; every previous live row binding differs from fresh promotion',
       decreasing_variant='next-i; every taken backedge advances i by1 without u64 overflow',
       binding_equivalence='only equality with fresh promotion consumes a25; all nonmatching values share the same exact path',
       binding_use_def=uses,induction_steps=records,initialization=vm.evidence(),exit=exit_vm.evidence(),
       cutpoints=[dict(before=back.decode(),after=cut.decode(),projection_sha256=sha(step)),dict(before=start_before.decode(),after=start_after.decode(),projection_sha256=sha(head))],
       whole_cutpoint_inverses_exact=True,production_body_modified=False,state_writes=0,
       original_owner_and_constructor_preconditions_required=True,max_steps=4096,max_depth=128)

def prove(source,previous,canonical,G,E,owner,tombstone,owner_raw):
    need((sha(source),sha(previous),sha(canonical))==(SOURCE,PREVIOUS,CANONICAL),'all three complete source identities')
    A,O,C=functions(source),functions(previous),functions(canonical)
    need((len(A),len(O),len(C))==(3747,3632,800),'complete current/previous/canonical populations')
    domain=owner_domain(owner_raw)
    for name in ('dptr','getw','so_uget','so_slot_lookup','so_version_release','so_storage_release','so_slot_drop','putw','tb221_graph_node_release_ordered','finish_command','graph_collect_since','graph_node_release','scalar_previous_typed_descriptor','half_mul_promote','half_addsub_tensor'):
        need(A[name]==O[name],'whole unchanged primitive/producer/lifecycle '+name)
    relationships={}
    for name in ('dtype_original_graph_node_release','tensor_row_release','gradient_unbind'):
        alias_name='scanad3845_previous_'+name;relationships[name]=alias(A[alias_name],alias_name,O[name],name)
    raw=A['scanad3845_raw_row_release'];old=C['retained_row_release_original']
    inverse=raw.replace(b'fn scanad3845_raw_row_release(',b'fn retained_row_release_original(',1).replace(b'"function":"scanad3845_unbind"',b'"function":"gradient_unbind"',1)
    need(inverse==old,'whole raw release equals original owner release with exact separately proved unbind boundary')
    Domain=domain_type(A,O,G,E);rows=[];subproofs=[]
    for helper in ('ranknmmad3128_geometry','rankn_views_geometry_valid','u1542_rankn_adview_geometry_valid','scanad3845_geometry','scanad3845_basic','scanad3845_plain','scanad3845_gradient'):
        d=Domain();vm=d.vm();arguments=(d.s,d.node,0)if helper=='scanad3845_gradient'else(d.s,d.node)
        got=vm.run(helper,arguments)
        need(got in(0,1)and type(got)is int and not d.effects and d.header_family_reads==0,'complete family-independent read-only subproof '+helper)
        subproofs.append(dict(function=helper,value=got,depends_on=list(Domain.summaries),evidence=vm.evidence()))
        if helper!='scanad3845_gradient':Domain.summaries[helper]=dict(value=got,fields=dict(d.fields),tables={k:dict(v)for k,v in d.tables.items()},headers=dict(d.headers))
    for name,args_suffix,want in (
      ('scanad3845_basic',(),1),('scanad3845_chain',(),0),('scanad3845_gradient',(0,),1),
      ('scanad3845_binding_node',(),0),('scanad3845_unbind',(),1),('gradient_unbind',(),1)):
        d=Domain();vm=d.vm()
        try:got=vm.run(name,(d.s,d.node)+args_suffix)
        except BaseException as error:raise ValueError(json.dumps(dict(root=name,error=str(error),last_path=vm.path[-30:],steps=vm.steps),sort_keys=True))from error
        need(got==want and not d.effects,'complete current no-gradient path '+name)
        rows.append(dict(function=name,value=got,evidence=vm.evidence()))
    incoming=incoming_proof(A,G,Domain)
    grouped={}
    for family in range(256):
        for name in ('tensor_row_release','dtype_original_graph_node_release','gradient_unbind'):
            observations=[]
            for current in (False,True):
                d=Domain(family=family);delegates=d.owners()
                def incoming_summary(args):
                    need(args==(d.s,d.node)and d.fields[400]==d.fields[384]==d.fields[392]==d.fields[360]==0,'exact proved fresh temporary incoming scope')
                    d.incoming_calls+=1;return 1
                if current:delegates['scanad3845_gradient_incoming']=incoming_summary
                vm=d.vm(delegates,bodies=A if current else O)
                try:got=vm.run(name,(d.s,d.node))
                except BaseException as error:raise ValueError(json.dumps(dict(root=name,current=current,family=family,error=str(error),last_path=vm.path[-25:],effects=repr(d.effects),last_calls=repr(vm.calls[-12:]),steps=vm.steps),sort_keys=True))from error
                need(got==1,'successful complete original FE release outcome')
                need(d.fields[240]==(1 if name=='gradient_unbind'else 0) and d.fields[304]==(0 if name=='dtype_original_graph_node_release'else 1),'complete descriptor retirement flags')
                observations.append(dict(current=current,return_value=got,effects=[(k,*[repr(v)for v in rest])for k,*rest in d.effects],fields={str(k):repr(v)for k,v in d.fields.items()},incoming_calls=d.incoming_calls,evidence=vm.evidence()))
            need(observations[0]['effects']==observations[1]['effects']and observations[0]['fields']==observations[1]['fields'],'whole original FE owner-call/write ordering and84 descriptor equality')
            item=dict(function=name,observations=observations)
            digest=sha(json.dumps(item,sort_keys=True,separators=(',',':')).encode())
            if digest not in grouped:grouped[digest]=dict(item,whole_trace_sha256=digest,families=[])
            grouped[digest]['families'].append(family)
    for name in ('tensor_row_release','dtype_original_graph_node_release','gradient_unbind'):
        need(sorted(f for row in grouped.values()if row['function']==name for f in row['families'])==list(range(256)),'every original family actually checked exactly once '+name)
    return dict(schema='heptatorch.NG.original-FE-current-release-source.v1',status='PASS_COMPLETE_CURRENT_FE_RELEASE_DOMAIN_ONLY',
       current_source_sha256=SOURCE,preceding_source_sha256=PREVIOUS,canonical_source_sha256=CANONICAL,
       original_owner_domain=domain,whole_aliases=relationships,raw_release_complete_inverse=True,
       incoming_scan=incoming,rows=rows,complete_family_partitions=list(grouped.values()),readonly_subproofs=subproofs,all256_original_family_values_checked=True,
       full84_descriptor_and_three_allocated_owner_rows=True,owner_effect_boundaries_whole_source_equal=True,
       original_native_all_eight_owner_tables_still_required=True,original_numeric_assertions_unchanged=True,
       native_executed=False,Torch_executed=False,full_FE_admission_complete=False)
