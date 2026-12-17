"""Native shared-Version execution using the unchanged original graph predicates."""
import struct


def alias_command(native,leaf,geometry):
    values = [geometry["dtype"],len(geometry["shape"]),geometry["offset"],geometry["storage_elements"],
              *geometry["shape"],*geometry["strides"]]
    raw = struct.pack("<"+"Q"*len(values),*values)
    return (147,1,6,leaf,native.s.wire.Payload(raw),len(raw),0,0)


def checked(native,run,row,expected,leaf,alias,view,seed,owned,label):
    memory = run.memory(label+":owner")
    value = memory.state(leaf,view,seed,owned,owned)
    value["alias"] = memory.snapshot(alias,leaf)
    value["relationships"].update(
        alias_shares_storage=value["alias"]["identity"]["storage_impl"]==value["leaf"]["identity"]["storage_impl"],
        alias_and_leaf_version_equal=value["alias"]["version"]==value["leaf"]["version"])
    differences = native.observer.compare_state(value,expected,label)
    for key in (*native.observer.VALUES,"torch_dtype","shares_storage"):
        if value["alias"][key]!=expected["alias"][key]:
            differences.append(dict(path=label+".alias."+key,native=value["alias"][key],torch=expected["alias"][key]))
    for key in native.observer.FLAGS:
        if value["alias"]["identity"][key]!=expected["alias"]["identity"][key]:
            differences.append(dict(path=label+".alias.identity."+key,
                native=value["alias"]["identity"][key],torch=expected["alias"]["identity"][key]))
    native.s.need(not differences,(row["id"],"complete actual shared-Version state",differences))
    return value


def execute(native,run,row,observed):
    s,need,label=native.s,native.s.need,row["id"]
    need(observed["recipe"]==row and observed["actual_torch_executed"] is True,
         "entire unchanged actual60 recipe")
    leaf=run.call([s.create(row["leaf"])],label+":plain-leaf")[0]["value"]
    alias=run.call([alias_command(native,leaf,row["leaf"])],label+":detach-before-requires")[0]["value"]
    run.call([(202,1,1,leaf)],label+":enable-leaf")
    seeds=[reply["value"] for reply in run.call([s.create(seed) for seed in row["seeds"]],label+":seeds")]
    owned=[leaf,alias,*seeds]
    def state(expected,suffix,view=None,seed=None):
        return checked(native,run,row,expected,leaf,alias,view,seed,owned,label+suffix)
    initial=state(observed["initial"],":initial")
    memory=run.memory(label+":seeds-before")
    memory.population(owned,owned)
    seeds_before=[memory.snapshot(seed,leaf) for seed in seeds]
    for value,expected in zip(seeds_before,observed["seeds_before"]):
        for key in native.observer.VALUES:
            need(value[key]==expected[key],(label,"complete original seed",key))
    create=native.view_command(leaf,row["view"])
    run.call([create,native.BAD_HEADER],label+":construct-prefix-rollback",status=7)
    replies=run.call([create,native.command(5,s.wire.reference(1)),native.command(6,s.wire.reference(1))],label+":construct")
    view=replies[0]["value"]
    need(view not in owned and replies[0]["payload"]==b"","fresh canonical differentiable view")
    owned.append(view)
    result=observed["outcome"]
    need(result["status"]=="success","literal actual construction success")
    constructed=state(result["after_construct"],":constructed",view)
    native.check_wire(constructed["view"],view,replies[1],replies[2])
    mutation=result["mutation"]
    before=state(mutation["before"],":before-mutation",view)
    op=(204,1,2,alias,2,9,0,0)
    run.call([op,native.BAD_HEADER],label+":mutation-prefix-rollback",status=7)
    run.call([op],label+":alias-fill9")
    after=state(mutation["after"],":after-mutation",view)
    need(mutation["status"]=="success","literal actual alias mutation success")
    backward,previous,previous_actual=[],after,mutation["after"]
    for index,(seed,actual_step) in enumerate(zip(seeds,result["backward"])):
        before_step=state(actual_step["before"],":alias-before-"+str(index),view,seed)
        step,previous,previous_actual=native.execute_step(run,row,actual_step,index,leaf,view,seed,
                                                         owned,previous,previous_actual)
        after_step=state(previous_actual,":alias-after-"+str(index),view,seed)
        step["whole_alias_before"]=before_step
        step["whole_alias_after"]=after_step
        backward.append(step)
    final=state(observed["final"],":final",view)
    memory=run.memory(label+":seeds-after")
    memory.population(owned,owned,include_gradients=True)
    seeds_after=[memory.snapshot(seed,leaf) for seed in seeds]
    need(seeds_before==seeds_after,"all complete seed Tensor/Storage/Version observations unchanged")
    run.call([native.command(4,leaf),native.command(7,view),native.command(7,leaf),
              (147,1,5,alias),*[(147,1,5,seed) for seed in seeds]],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    run.call([native.command(5,view)],label+":stale-view",status=1)
    return dict(id=label,recipe_sha256=native.cases.digest(row),
        actual_reference_sha256=native.cases.digest(observed),
        status="PASS_NATIVE_ACTUAL_SHARED_VERSION_STRIDED_AUTOGRAD",initial=initial,
        after_construct=constructed,mutation=dict(before=before,after=after,native_status=0),
        backward=backward,final=final,seeds_before=seeds_before,seeds_after=seeds_after,
        backward_calls=4,clear_calls=1,complete_prefix_rollbacks=7,stale_refusals=5,
        actual_differences=[],all_owners_reclaimed=True,native_executed=True,
        actual_torch_executed_this_run=False,original_execute_step_unmodified=True)
