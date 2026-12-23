"""Corruption controls for the complete source guard, never native test cases."""
import types

def run(capture, old, guard_factory, partition, engine_source):
    outcomes = []
    def fresh():
        module = types.ModuleType("_fe97_negative_engine")
        module.__file__ = __file__
        exec(compile(engine_source, "fe97-engine-control", "exec", dont_inherit=True, optimize=0), module.__dict__)
        module.configure(capture, old, guard_factory(), partition)
        return module
    def reject(name, action, contains=None):
        try:
            action()
        except (AssertionError, ValueError, RuntimeError) as exc:
            message = str(exc)
            if contains is not None:
                assert contains in message, (name, "unexpected refusal", message)
            outcomes.append(dict(name=name,rejected=True,error_type=type(exc).__name__,message=message))
        else:
            raise AssertionError("corruption was incorrectly admitted: " + name)
    def replace(engine,name,old,new):
        body = engine.A[name].decode()
        if body.count(old) != 1:
            raise LookupError(("negative mutation anchor must exist exactly once",name,old))
        engine.A[name] = body.replace(old,new,1).encode()
        assert engine.A[name] != body.encode()

    def write_prefix():
        e=fresh()
        line="block start(start_s:mutbuf,start_node:u64)\n"
        replace(e,"dtype_original_graph_node_release",line,line+
                '  forbidden_zero:u64 = const() {"value":0}\n'
                '  forbidden_write:u64 = call(start_s,forbidden_zero,forbidden_zero) {"function":"putw"}\n')
        e.root_probe("dtype_original_graph_node_release",0)
    reject("new-owner-write-before-old-delegate",write_prefix,"unadmitted call: putw")

    def wrong_argument():
        e=fresh()
        old='  a22:u64 = call(release_s,release_node) {"function":"scanad3845_row_release"}\n'
        new='  wrong_node:u64 = const() {"value":0}\n  a22:u64 = call(release_s,wrong_node) {"function":"scanad3845_row_release"}\n'
        replace(e,"tensor_row_release",old,new)
        e.root_probe("tensor_row_release",0)
    reject("changed-release-original-node",wrong_argument)

    def force_gradient_constructor():
        e=fresh()
        replace(e,"typed_descriptor","v7:bool = compare.eq(start_requires,v6)",
                "v7:bool = compare.eq(v6,v6)")
        d=e.Domain(dtype=5);shape=e.G.Symbol("original-shape-address",minimum=1,maximum=e.M-8)
        vm=d.vm({"f64ad_previous_typed_descriptor":lambda args:d.node})
        vm.run("typed_descriptor",(d.s,1,shape,0,1,5))
    reject("requires-false-routed-to-gradient-constructor",force_gradient_constructor,"unadmitted call: putw")

    def changed_valid_bound():
        e=fresh()
        replace(e,"valid",'v6:u64 = const() {"value":4}','v6:u64 = const() {"value":0}')
        e.small_proofs()
    reject("rank-one-refused-by-new-valid-wrapper",changed_valid_bound,"unadmitted call: terror")

    def wrong_public_word():
        e=fresh()
        replace(e,"retained_publish_original",
                "public_word:u64 = select(already_public,previous_public_word,v163)",
                "public_word:u64 = select(already_public,previous_public_word,previous_public_word)")
        e.small_proofs()
    reject("publication-keeps-temporary-root-two",wrong_public_word)

    def forged_view():
        e=fresh();d=e.Domain();d.fields[664]=1
        d.vm().run("to_view_base_release",(d.s,d.node,e.G.Symbol("arbitrary-ng-root")))
    reject("unproved-view-state-at-release",forged_view,"unadmitted call: terror")

    def forged_gradient():
        e=fresh();d=e.Domain(220);d.fields[384]=1
        d.vm().run("gradient_binding",(d.s,d.node))
    reject("unproved-private-gradient-handle",forged_gradient)

    def already_dead():
        e=fresh();d=e.Domain(live=0)
        d.vm().run("ranknmmad3128_gc_selected",(d.s,d.node))
    reject("promotion-live-cleared-before-gc-prefix",already_dead,"unadmitted call: terror")

    def forced_census():
        e=fresh()
        replace(e,"scanad3845_gradient_incoming","a26:bool = compare.eq(a25,row_node)",
                "a26:bool = compare.ne(a25,row_node)")
        e.root_probe("dtype_original_graph_node_release",0)
    reject("zero-incoming-forces-unproved-other-node-census",forced_census)

    def wrong_kind():
        e=fresh();d=e.Domain();d.slot((d.s,4,d.handles[1]))
    reject("undeclared-owner-kind",wrong_kind,"unproved allocated owner handle")
    def wrong_handle():
        e=fresh();d=e.Domain();d.slot((d.s,1,d.handles[2]))
    reject("allocated-handle-kind-mismatch",wrong_handle,"unproved allocated owner handle")
    def outside_descriptor():
        e=fresh();d=e.Domain();d.getw((d.s,e.G.add(d.p,672)))
    reject("read-outside-complete-84-word-descriptor",outside_descriptor,"unexpected state read")

    def arithmetic(value,divisor):
        e=fresh()
        body=(b'fn bad_div(a:u64,b:u64) -> (u64) effects(read,write,trap) entry(start)\n'
              b'block start(a:u64,b:u64)\n  v:u64 = int.div.checked(a,b)\n  ret(v)\nend\n')
        vm=e.G.GuardVM({"bad_div":body},inline=("bad_div",),max_steps=4096)
        vm.run("bad_div",(value,divisor))
    reject("checked-divisor-zero",lambda:arithmetic(8,0),"concrete checked unsigned division")
    e=fresh()
    reject("unbounded-symbolic-division",lambda:arithmetic(e.G.Symbol("unknown"),4),
           "concrete checked unsigned division")
    def invalid_affine():
        e=fresh();g=e.G
        g.compare("lt",g.Symbol("same",0,0,1000),g.Symbol("same",1,2,1002))
    reject("uncorrelated-affine-bounds-not-assumed",invalid_affine,"comparison is not decided")
    def symbolic_subtract(offset,minimum,amount):
        e=fresh()
        body=(b'fn bad_sub(a:u64,b:u64) -> (u64) effects(read,write,trap) entry(start)\n'
              b'block start(a:u64,b:u64)\n  v:u64 = int.sub.wrap(a,b)\n  ret(v)\nend\n')
        vm=e.G.GuardVM({"bad_sub":body},inline=("bad_sub",),max_steps=4096)
        vm.run("bad_sub",(e.G.Symbol("word",offset,minimum,1000),amount))
    reject("symbolic-subtraction-underflow-not-assumed",lambda:symbolic_subtract(2,1,2),
           "concrete unsigned guard arithmetic")
    reject("symbolic-subtraction-wrapped-offset-not-assumed",lambda:symbolic_subtract(0,1,1),
           "concrete unsigned guard arithmetic")

    def unknown_call_once():
        e=fresh()
        line='  v20:u64 = call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype) {"function":"unifiedhalf2876_previous_typed_descriptor"}\n'
        replace(e,"typed_descriptor",line,line.replace("unifiedhalf2876_previous_typed_descriptor","unproved_new_constructor"))
        e.small_proofs()
    reject("unknown-constructor-call-not-discarded",unknown_call_once,"unadmitted call: unproved_new_constructor")
    assert len(outcomes)==18 and all(row["rejected"] for row in outcomes)
    return dict(schema="heptatorch.fe97-source-domains.corruption-controls.v1",
                count=len(outcomes), all_rejected=True, controls=outcomes,
                original_native_case_population_changed=False,
                native_or_reference_producer_started=False)
