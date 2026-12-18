"""Deterministic retained-gradient source emitter for the complete fixed 3204 parent."""
import hashlib

PARENT = {"bytes":10443083,"sha256":"95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188"}
CANDIDATE = {"bytes":10471982,"sha256":"71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5"}
REPLACED = tuple(["gradient_get_public","ranknmmad3128_gradient_public","gradient_assign","retained_enable","softmin_output_previous_retained_enable","retained_query","ranknmmad3128_audit_shape","ua2019_dtype_original_gradient_audit","ranknmmad3128_node","ranknmmad3128_backward"])
ADDED = tuple(["ranknretain_v1_binding","ranknretain_v1_target","ranknretain_v1_public_node","ranknretain_v1_allocate_admit","ranknretain_v1_allocate","ranknretain_v1_sum_fresh","ranknretain_v1_accumulate","ranknretain_v1_grad_get","ranknretain_v1_grad_clear","ranknretain_v1_copy_seed","ranknretain_v1_capture"])
CLONES = tuple(tuple(row) for row in [["ranknmmad3128_allocate_admit","ranknretain_v1_allocate_admit"],["ranknmmad3128_allocate","ranknretain_v1_allocate"],["ranknmmad3128_accumulate_fill","ranknretain_v1_sum_fresh"],["ranknmmad3128_accumulate","ranknretain_v1_accumulate"],["ranknmmad3128_grad_get","ranknretain_v1_grad_get"],["ranknmmad3128_grad_clear","ranknretain_v1_grad_clear"]])
AUTHORED = tuple(["ranknretain_v1_binding","ranknretain_v1_target","ranknretain_v1_public_node","ranknretain_v1_copy_seed","ranknretain_v1_capture"])
HEADER = b"hia-asm.v1 hepta.hia.program.v8 retain_fragment\n"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "complete byte source required")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def stage(body, record):
    need(set(record) == {"before", "after", "occurrences", "positions", "original", "derived"},
         "exact derivation stage fields")
    before, after = record["before"].encode("ascii"), record["after"].encode("ascii")
    count, positions = record["occurrences"], record["positions"]
    need(before and after and before != after and type(count) is int and count > 0,
         "nonempty exact edit")
    need(type(positions) is list and len(positions) == count
         and all(type(at) is int and at >= 0 for at in positions)
         and positions == sorted(set(positions)), "complete ordered edit positions")
    need(pin(body) == record["original"] and body.count(before) == count,
         "whole original edit source and occurrences")
    found, cursor = [], 0
    while True:
        at = body.find(before, cursor)
        if at < 0:
            break
        found.append(at)
        cursor = at + len(before)
    need(found == positions, "all original edit positions")
    result = body.replace(before, after)
    need(pin(result) == record["derived"] and result.count(after) == count
         and result.replace(after, before) == body, "whole edit global inverse")
    inverse = result
    for index in reversed(range(count)):
        at = positions[index] + index * (len(after) - len(before))
        need(inverse[at:at + len(after)] == after, "whole edit inverse interval")
        inverse = inverse[:at] + before + inverse[at + len(after):]
    need(inverse == body, "whole edit coordinate inverse")
    return result


def derive(body, record):
    need(pin(body) == record["original"], "complete original function pin")
    for edit in record["stages"]:
        body = stage(body, edit)
    need(pin(body) == record["derived"], "complete derived function pin")
    return body


def fragment(raw, names, parser):
    raw.decode("ascii")
    parsed = parser.parse_source(HEADER + raw)
    bodies = parsed["definitions"]
    need(not parsed["imports"] and not parsed["exports"]
         and tuple(bodies) == names and b"".join(bodies.values()) == raw,
         "complete ordered fragment without hidden bytes")
    return bodies


def emit(parent, recipes, helper_raw, replacement_raw, parser):
    need(pin(parent) == PARENT, "only the complete fixed historical3204 parent is supported")
    parent.decode("ascii")
    need(set(recipes) == {"schema", "profile", "parent", "candidate", "replacements", "clones",
                          "authored", "helper_source", "replacement_source"}, "exact derivation fields")
    need(recipes["schema"] == "heptatorch.rankn-retain3204.derivation.v1"
         and recipes["profile"] == "received-historical3204-single"
         and recipes["parent"] == PARENT and recipes["candidate"] == CANDIDATE,
         "fixed parent and candidate contract")
    old_parse = parser.parse_source(parent)
    old = old_parse["definitions"]
    need(len(old) == 3204 and not old_parse["imports"] and not old_parse["exports"],
         "whole original 3204 definitions")
    need(pin(helper_raw) == recipes["helper_source"]
         and pin(replacement_raw) == recipes["replacement_source"], "entire fragment pins")
    helpers = fragment(helper_raw, ADDED, parser)
    replacements = fragment(replacement_raw, REPLACED, parser)
    need(not set(ADDED) & set(old), "all eleven helper names are new")
    need(tuple(row["name"] for row in recipes["replacements"]) == REPLACED,
         "all ten replacement recipes in exact order")
    need(tuple((row["original_name"], row["name"]) for row in recipes["clones"]) == CLONES,
         "all six helper clones in exact order")
    need(tuple(row["name"] for row in recipes["authored"]) == AUTHORED,
         "all five authored helpers in exact order")
    need(set(AUTHORED) | {name for _, name in CLONES} == set(ADDED)
         and not set(AUTHORED) & {name for _, name in CLONES}, "complete helper derivation census")
    for row in recipes["replacements"]:
        need(set(row) == {"name", "original", "derived", "stages"}, "replacement fields")
        need(derive(old[row["name"]], row) == replacements[row["name"]],
             "every complete replacement byte is derived from the fixed parent")
    for row in recipes["clones"]:
        need(set(row) == {"original_name", "name", "original", "derived", "stages"}, "clone fields")
        need(derive(old[row["original_name"]], row) == helpers[row["name"]],
             "every complete cloned helper byte is derived from the fixed parent")
    for row in recipes["authored"]:
        need(set(row) == {"name", "derived"} and pin(helpers[row["name"]]) == row["derived"],
             "complete authored helper identity")
    source, edits = parent, []
    for name in REPLACED:
        before, after, previous = old[name], replacements[name], source
        need(source.count(before) == 1 and after not in source, "unique full function replacement")
        at = source.index(before)
        source = source.replace(before, after, 1)
        need(source.count(after) == 1 and source.replace(after, before, 1) == previous
             and source[:at] + before + source[at + len(after):] == previous,
             "both whole-source forward-stage inverses")
        edits.append(dict(name=name, position=at, before_bytes=len(previous), after_bytes=len(source),
                          original=pin(before), derived=pin(after), whole_stage_dual_inverse=True))
    source += helper_raw
    need(pin(source) == CANDIDATE, "entire fixed 3215 candidate source")
    current_parse = parser.parse_source(source)
    current = current_parse["definitions"]
    need(tuple(current) == tuple(old) + ADDED and len(current) == 3215,
         "all original definitions followed by eleven exact helpers")
    need({name for name in old if current[name] != old[name]} == set(REPLACED),
         "exact ten changed original functions")
    need(all(current[name] == body for name, body in old.items() if name not in REPLACED),
         "all 3194 other original bodies unchanged")
    need(all(current[name] == helpers[name] for name in ADDED), "every complete helper appended exactly")
    global_inverse = source[:-len(helper_raw)]
    coordinate_inverse = global_inverse
    for edit in reversed(edits):
        name, at = edit["name"], edit["position"]
        before, after = old[name], replacements[name]
        need(global_inverse.count(after) == 1
             and coordinate_inverse[at:at + len(after)] == after, "complete inverse body and interval")
        global_inverse = global_inverse.replace(after, before, 1)
        coordinate_inverse = coordinate_inverse[:at] + before + coordinate_inverse[at + len(after):]
        need(global_inverse == coordinate_inverse and len(global_inverse) == edit["before_bytes"],
             "whole reverse-stage byte equality")
    need(global_inverse == parent and coordinate_inverse == parent, "two complete parent inverses")
    proof = dict(parent=PARENT, source=CANDIDATE, parent_functions=3204, functions=3215,
                 changed=list(REPLACED), added=list(ADDED), unchanged_parent_functions=3194,
                 clone_functions=len(CLONES), clone_stages=sum(len(row["stages"]) for row in recipes["clones"]),
                 whole_source_edits=edits, whole_added_source=pin(helper_raw),
                 whole_global_inverse=True, whole_coordinate_inverse=True,
                 every_original_body_verified=True, every_helper_derivation_verified=True)
    return source, proof, old_parse, current_parse
