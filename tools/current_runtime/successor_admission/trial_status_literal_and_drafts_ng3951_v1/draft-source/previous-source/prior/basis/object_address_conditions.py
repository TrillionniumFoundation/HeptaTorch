"""Composable exact equations and explicit physical-range premises for NG3951."""
import hashlib

FUNCTIONS=("so_data_base","so_state_size","object_size","so_uget","object_address","getw","putw","put4","memory_fill","so_uput","so_fill_range","so_copy_range","dptr")

def sha(raw):return hashlib.sha256(raw).hexdigest()

def derive(b,E):
    c,v=E.constant,E.variable;w=v("state","mutbuf");src=v("source","readbuf")
    S,P,A,B,N,X=[v(n)for n in("slots","pool","address","source_offset","length","value")]
    physical=v("translated_address");page=v("descriptor_page_pointer");node=v("node")
    D=lambda s:E.add(E.multiply(s,c(552)),c(144))
    bad=E.bool_or(E.bool_or(E.compare("lt",S,c(4)),E.compare("gt",S,c(65536))),E.bool_or(E.compare("lt",P,c(16)),E.compare("gt",P,c(1073741824))))
    misaligned=E.bool_or(E.compare("ne",E.bit_and(S,E.subtract(S,c(1))),c(0)),E.compare("ne",E.bit_and(P,c(15)),c(0)))
    rows={}
    def run(name,args,expected,delegates=None):
        report=E.execute(b[name],args,delegates)
        E.need(report["name"]==name and len(report["paths"])==len(expected),"complete path population "+name)
        remaining=list(expected)
        for path in report["paths"]:
            candidate=(path["guards"],path["value"].term,path["events"])
            matches=[i for i,item in enumerate(remaining)if item==candidate]
            E.need(len(matches)==1,"whole derived equation and effects "+name)
            remaining.pop(matches[0])
        E.need(not remaining,"all complete path equations matched")
        rows[name]=E.serializable(report)
    def call_event(name,args,result):
        return {"op":"call","callee":name,"arguments":[a.term for a in args],"result":result.term}
    run("so_data_base",[S],[([],D(S).term,[])])
    def data_base(name,args):
        E.need(name=="so_data_base"and len(args)==1,"proved complete data-base dependency")
        return D(args[0])
    good_size=E.select(misaligned,c(0),E.add(D(S),P))
    run("so_state_size",[S,P],[([(bad.term,True)],c(0).term,[]),([(bad.term,False)],good_size.term,[call_event("so_data_base",[S],D(S))])],data_base)
    size=v("so_state_size_result")
    def state_size(name,args):
        E.need(name=="so_state_size"and args==(S,P),"exact independent size dependency")
        return size
    run("object_size",[S,P],[([],E.add(c(E.H),size).term,[call_event("so_state_size",[S,P],size)])],state_size)
    def load_word(base):
        value=c(0);events=[]
        for i in range(8):
            at=E.cast(E.add(base,c(i)),"usize")
            byte=E.V("u8",("load8",w.term,at.term,0),0,255)
            events.append({"op":"buffer.load","arguments":[w.term,at.term],"result":byte.term})
            value=E.bit_or(value,E.shift(E.cast(byte,"u64"),c(8*i),left=True))
        return value,events
    value,loads=load_word(E.add(c(E.H),A))
    run("so_uget",[w,A],[([],value.term,loads)])
    def object_dependencies(name,args):
        if name=="so_uget":
            E.need(args==(w,c(16)),"only actual slots word may parameterize translation")
            return S
        return data_base(name,args)
    selected=E.compare("ge",A,c(E.T))
    translated=E.add(E.add(c(E.H),D(S)),E.bit_and(A,c(E.T-1)))
    run("object_address",[w,A],[([(selected.term,True)],translated.term,[call_event("so_uget",[w,c(16)],S),call_event("so_data_base",[S],D(S))]),([(selected.term,False)],A.term,[])],object_dependencies)
    def object_summary(name,args):
        E.need(name=="object_address"and args==(w,A),"same proved object-address arguments")
        return physical
    address_event=call_event("object_address",[w,A],physical)
    value,loads=load_word(physical)
    run("getw",[w,A],[([],value.term,[address_event]+loads)],object_summary)
    def stores(base,width):
        return [{"op":"buffer.store","arguments":[w.term,E.cast(E.add(base,c(i)),"usize").term,E.cast(E.shift(X,c(8*i)),"u8").term]}for i in range(width)]
    run("putw",[w,A,X],[([],X.term,[address_event]+stores(physical,8))],object_summary)
    run("put4",[w,A,X],[([],X.term,[address_event]+stores(physical,4))],object_summary)
    run("so_uput",[w,A,X],[([],c(0).term,stores(E.add(c(E.H),A),8))])
    fill=lambda base:{"op":"buffer.fill_range","arguments":[w.term,E.cast(base,"usize").term,E.cast(N,"usize").term,E.cast(X,"u8").term]}
    run("memory_fill",[w,A,N,X],[([],c(0).term,[address_event,fill(physical)])],object_summary)
    run("so_fill_range",[w,A,N,X],[([],c(0).term,[fill(E.add(c(E.H),A))])])
    copy={"op":"buffer.copy_range","arguments":[w.term,src.term,E.cast(E.add(c(E.H),A),"usize").term,E.cast(E.add(c(E.H),B),"usize").term,E.cast(N,"usize").term]}
    run("so_copy_range",[w,src,A,B,N],[([],c(0).term,[copy])])
    table=E.add(c(4096),E.multiply(E.shift(node,c(8)),c(8)))
    def page_lookup(name,args):
        E.need(name=="getw"and args==(w,table),"exact complete descriptor page-table lookup")
        return page
    descriptor=E.add(page,E.multiply(E.bit_and(node,c(255)),c(672)))
    run("dptr",[w,node],[([],descriptor.term,[call_event("getw",[w,table],page)])],page_lookup)
    return rows

def prove(b,old,E):
    E.need(set(b)==set(FUNCTIONS)and set(old)==set(FUNCTIONS),"all and only complete primitive bodies")
    E.need(all(b[n]==old[n]for n in FUNCTIONS),"whole old/new primitive inverse, not source-label substitution")
    rows=derive(b,E)
    maximum=E.H+552*65536+144+1073741824
    E.need(maximum==1110057104 and maximum<1<<31,"exact admitted extent upper bound")
    return {"status":"PASS_EXACT_PRIMITIVE_EQUATIONS_WITH_EXPLICIT_OWNER_PREMISES","primitive_count":len(FUNCTIONS),"whole_function_inverse":{n:{"bytes":len(b[n]),"sha256":sha(b[n]),"body":b[n].decode(),"old_new_equal":True}for n in FUNCTIONS},"complete_source_derivations":rows,"capacity_nonzero_domain":{"slots_range":[4,65536],"slots_power_of_two_required":True,"pool_range":[16,1073741824],"pool_mod_16":0,"data_base_formula":"552*S+144","maximum_owner_bytes":maximum,"object_size_nonzero_does_not_admit_capacity":True},"source_exact_slots_read":{"logical_offset":16,"physical_half_open_range":[E.H+16,E.H+24],"bytes":8,"little_endian":True},"mandatory_conditions":["usize has 64 unsigned bits for the exact cast interpreter; any narrower target needs its own proven bounds.","S is the current eight-byte so_uget(state,16) word, and so_state_size(S,P) is nonzero.","A tagged logical extent T+q of length L obeys 0<=q, 0<=L and q+L<=P; a descriptor occupies a complete valid 672-byte interval within its allocation.","All logical additions remain on the same side of T and have no u64 wrap; all translated accesses lie inside the designated live buffer.","S stays unchanged across the compared accesses. Every intervening physical write is disjoint from [139280,139288), or has a separately proved identical eight-byte postword.","All compared descriptor/data extents are independently proven disjoint or explicitly aliased by the owner theorem; no such fact follows merely from a symbolic parameter name.","Changing S while cloning/resizing a different owner requires a separate copy/relocation proof. The affine map here is local to one fixed S.","A disjoint field write preserves the complete kind word only when its entire actual byte interval avoids descriptor bytes [40,48). Partial zeroing is not a non-scan proof."],"all_owner_write_sites_discharged":False,"descriptor_kind_induction_proved":False,"full_source33_admission":"HOLD","native_executed":False,"original_guard_domains_modified":False}
