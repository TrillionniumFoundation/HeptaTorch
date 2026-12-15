"""Additional current2019 applicability for the two unchanged Half FE predicates.

The complete original 800-source contracts remain historical witnesses. This
module proves their 49 named obligations on the actual source and the bounded
three-descriptor path. No native observation or expected value is synthesized.
"""
import hashlib,json,re,types
from pathlib import Path
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
OLD_SOURCE="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
OLD_IMAGE="083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
OWNER_SHA="6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,expected,inputs,name):
    raw=inputs.bind(path,expected);m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def ordered_calls(body):
    return [json.loads(line[line.index(b"{"):])["function"] for line in body.splitlines() if b" = call("in line]
def prove(repository,inputs):
    repository=Path(repository).resolve(strict=True)
    inputs.bind(Path(__file__).resolve())
    context=json.loads(inputs.bind(repository/"tests/common2019_dtype_fixture_adapter_v1/context.json"))
    build=Path(context["build_directory"]).resolve(strict=True)
    m=load(repository/"tests/common2019_sum_f32_v1/source_binding.py",
        "650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35",inputs,"half_FE_whole_source_parser")
    current=inputs.bind(build/"runtime.hepta",SOURCE)
    baseline,relation=m.restore_canonical(current,inputs.bind)
    need(sha(baseline)==OLD_SOURCE and relation["whole_inverse_exact"],"entire current source inverse first")
    _,old=m.functions(baseline,800);_,new=m.functions(current,2019)
    contracts=(
        json.loads(inputs.bind(repository/"tools/current_runtime/half_addsub_fe_owner_contract.json",
                              "1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54")),
        json.loads(inputs.bind(repository/"tools/current_runtime/half_addsub_fe_tombstone_contract.json",
                              "5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262")))
    need(contracts[0]["source_sha256"]==OLD_SOURCE and contracts[1]["source"]["sha256"]==OLD_SOURCE,
         "the two complete frozen contracts remain explicitly historical800")
    names=set(contracts[0]["function_identities"])|set(contracts[1]["functions"])
    need(len(names)==49,"all49 original constructor/publication/cleanup obligations")
    for table,ordered in((contracts[0]["function_identities"],True),(contracts[1]["functions"],False)):
        for name,row in table.items():
            need(len(old[name])==row["bytes"] and sha(old[name])==row["sha256"]
                 and (ordered_calls(old[name])if ordered else sorted(set(ordered_calls(old[name]))))==row["calls"],
                 "whole original contracted function and calls: "+name)
    changed={n for n in names if new[n]!=old[n]}
    need(changed=={"retained_publish_original","retained_row_release_original","to_view_base_release"},
         "exactly three complete changed obligations")
    publish=new["retained_publish_original"]
    need(sha(publish)=="c3b5236da6ac77640c81cc6f6a4a1778a7bb1f5bee3bec15215ac5d0690198b0",
         "whole current public-root publisher")
    restored=m.between(publish,
        b"  branch v28 b5(v19,v20,v21) protocol_nonzero(v19,v21,v26)\n",
        b"block b5(v29:mutbuf,v30:u64,v31:u64)\n",
        b"  branch v28 b5(v19,v20,v21) b15(v19,v21)\n","public nonzero branch")
    restored=m.replace(restored,
        b'  previous_public_word:u64 = call(v158,v162) {"function":"getw"}\n'
        b'  previous_public_count:u64 = call(previous_public_word) {"function":"native_softmin_protocol_public_count"}\n'
        b'  already_public:bool = compare.ge(previous_public_count,v163)\n'
        b'  public_word:u64 = select(already_public,previous_public_word,v163)\n'
        b'  v164:u64 = call(v158,v162,public_word) {"function":"putw"}\n',
        b'  v164:u64 = call(v158,v162,v163) {"function":"putw"}\n',"final publication word")
    need(restored==old["retained_publish_original"]
         and sha(new["native_softmin_protocol_public_count"])=="c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621",
         "whole publisher inverse and exact ordinary-count decoder")
    gateway=new["retained_row_release_original"]
    need(sha(gateway)=="4309c73d64b5d935a4371531124a93709119bd6b9263d1ccd5a41470082f8622"
         and m.rename(new["rankn_previous_retained_row_release_original"],
                      "rankn_previous_retained_row_release_original","retained_row_release_original")==old["retained_row_release_original"]
         and b'  v3:u64 = const() {"value":4}\n  v4:bool = compare.le(v2,v3)\n'in gateway
         and b'  branch v10 old(s,node) extended(s,node,v1)\n'in gateway,
         "whole rank-at-most-four original release and exact dispatch")
    view=m.replace(new["to_view_base_release"],b'"function":"rankn_adview_common_private_base"',
                    b'"function":"private_tensor"',"view release private lookup")
    need(view==old["to_view_base_release"],"complete original no-view cleanup body inverse")
    support=contracts[0]["support_unit"]
    old_unit=inputs.bind(repository/support["path"],support["sha256"])
    actual_unit=inputs.bind(build/"rng03.hepta",support["sha256"])
    need(old_unit==actual_unit and len(old_unit)==support["bytes"],"actual linked rng03 unit remains whole-byte-identical")
    for name,row in contracts[0]["support_function_identities"].items():
        matches=list(re.finditer(rb"^fn "+name.encode()+rb"\([^\n]*\n.*?^end\n",actual_unit,re.M|re.S))
        need(len(matches)==1 and len(matches[0][0])==row["bytes"] and sha(matches[0][0])==row["sha256"]
             and ordered_calls(matches[0][0])==row["calls"],"complete linked scalar support: "+name)
    return dict(schema="heptatorch.current2019.half-FE.finite-source-applicability.v1",
        source_sha256=SOURCE,historical_source_sha256=OLD_SOURCE,
        complete_current_source_inverse=relation,
        contracted_functions=49,whole_unchanged_functions={n:sha(new[n])for n in sorted(names-changed)},
        changed_functions={n:dict(before_sha256=sha(old[n]),after_sha256=sha(new[n]))for n in sorted(changed)},
        exact_publisher_whole_inverse=True,ordinary_public_counts=[0,1],
        rank_at_most_four_release_calls_exact_original_body=True,
        view_release_whole_private_callee_inverse=True,
        actual_linked_support_unit_sha256=support["sha256"],
        exact_FE_requests=contracts[1]["exact_scope"],
        full_original_endpoint_Owner_predicate_still_required=True,
        intermediate_owner_inferred=False,native_executed=False,Torch_executed=False,
        universal_behavior_equivalence_claimed=False)
def current_owner(repository,inputs,original_module):
    path=Path(repository)/"tests/current_runtime_half_fe_owner.py"
    original=inputs.bind(path,OWNER_SHA)
    need(original_module.SOURCE==OLD_SOURCE and original_module.IMAGE==OLD_IMAGE,
         "original frozen FE contract loaded with its true historical identities")
    changes=((("SOURCE = '"+OLD_SOURCE+"'").encode(),("SOURCE = '"+SOURCE+"'").encode()),
             (("IMAGE = '"+OLD_IMAGE+"'").encode(),("IMAGE = '"+IMAGE+"'").encode()))
    adapted=original
    for before,after in changes:
        need(adapted.count(before)==1 and after not in adapted,"one exact FE identity assignment")
        adapted=adapted.replace(before,after,1)
    restored=adapted
    for before,after in reversed(changes):
        need(restored.count(after)==1,"one inverse FE identity assignment");restored=restored.replace(after,before,1)
    need(restored==original,"whole original FE source inverse; no predicate changed")
    m=types.ModuleType("current2019_complete_original_FE_owner");m.__file__=str(path)
    exec(compile(adapted,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    a,b=original_module.verify_fe_promotion_tombstone,m.verify_fe_promotion_tombstone
    need(a.__code__.co_code==b.__code__.co_code and a.__code__.co_consts==b.__code__.co_consts,
         "complete original all84 words/all8tables/allocator endpoint predicate")
    return m,dict(original_sha256=sha(original),adapted_sha256=sha(adapted),
                  whole_source_inverse_exact=True,changed_assignments=["SOURCE","IMAGE"],
                  original_predicate_code_and_constants_unchanged=True,
                  explicit_in_memory_identity_adaptation=True)
