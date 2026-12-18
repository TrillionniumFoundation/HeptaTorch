"""Small source-only interpreter for exact HIA integer/boolean route blocks.

Descriptor fields are symbolic values. No buffer, address, external function,
tensor arithmetic or HIA executable is evaluated by this module.
"""
import json
import re


def need(ok, message):
    if not ok:
        raise ValueError(message)


def symbol(name, kind="u64"):
    return ("symbol", name, kind)


def field(node, offset):
    return ("field", node, offset)


def key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def boolean(op, *values):
    need(op in ("and", "or"), "only the original boolean operators")
    flat = []
    for value in values:
        if value is (False if op == "and" else True):
            return value
        if value is (True if op == "and" else False):
            continue
        if isinstance(value, tuple) and value and value[0] == op:
            flat.extend(value[1])
        else:
            flat.append(value)
    rows = {key(v): v for v in flat}
    ordered = tuple(rows[k] for k in sorted(rows))
    if not ordered:
        return op == "and"
    if len(ordered) == 1:
        return ordered[0]
    return (op, ordered)


def compare(op, left, right):
    need(op in ("eq", "ne", "lt", "le", "gt", "ge"), "closed integer comparison set")
    if type(left) is int and type(right) is int:
        return {"eq": left == right, "ne": left != right, "lt": left < right,
                "le": left <= right, "gt": left > right, "ge": left >= right}[op]
    if left == right:
        return op in ("eq", "le", "ge")
    return ("compare", op, left, right)


def word_or(left, right):
    if left == 0:
        return right
    if right == 0:
        return left
    if type(left) is int and type(right) is int:
        return left | right
    return ("word_or", left, right)


def parameters(text):
    if not text:
        return []
    result = []
    for part in text.split(","):
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+)", part)
        need(match is not None, "whole typed block parameter")
        result.append((match.group(1), match.group(2)))
    return result


def names(text):
    if not text:
        return []
    rows = text.split(",")
    need(all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n) for n in rows),
         "only direct SSA operands")
    return rows


def parse_function(source):
    lines = source.splitlines(True)
    need(source.endswith("end\n") and lines[0].startswith("fn ")
         and lines[-1] == "end\n", "whole original HIA function extent")
    header = re.fullmatch(r"fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n", lines[0])
    need(header is not None, "whole exact HIA function header")
    blocks = {}
    starts = [i for i, line in enumerate(lines) if line.startswith("block ")]
    need(starts and starts[0] == 1, "block immediately follows function header")
    for pos, start in enumerate(starts):
        end = starts[pos + 1] if pos + 1 < len(starts) else len(lines)-1
        match = re.fullmatch(r"block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n", lines[start])
        need(match is not None and match.group(1) not in blocks, "one unique complete block")
        block = dict(name=match.group(1), parameters=parameters(match.group(2)),
                     source="".join(lines[start:end]), instructions=[], terminal=None)
        for line in lines[start+1:end]:
            assignment = re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?\n", line)
            if assignment:
                need(block["terminal"] is None, "no instructions after a terminator")
                block["instructions"].append(dict(name=assignment.group(1), kind=assignment.group(2),
                    op=assignment.group(3), args=names(assignment.group(4)),
                    attrs=json.loads(assignment.group(5)) if assignment.group(5) else {}, source=line))
                continue
            branch = re.fullmatch(r"  branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n", line)
            jump = re.fullmatch(r"  jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n", line)
            ret = re.fullmatch(r"  ret\(([^)]*)\)\n", line)
            need(block["terminal"] is None and sum(x is not None for x in (branch,jump,ret)) == 1,
                 "one complete supported block terminator")
            if branch:
                block["terminal"] = dict(op="branch", condition=branch.group(1),
                    yes=(branch.group(2),names(branch.group(3))),
                    no=(branch.group(4),names(branch.group(5))), source=line)
            elif jump:
                block["terminal"] = dict(op="jump", target=(jump.group(1),names(jump.group(2))), source=line)
            else:
                block["terminal"] = dict(op="ret", args=names(ret.group(1)), source=line)
        need(block["terminal"] is not None, "complete block terminal")
        blocks[block["name"]] = block
    for block in blocks.values():
        terminal = block["terminal"]
        targets = [terminal["yes"],terminal["no"]] if terminal["op"] == "branch" else [terminal["target"]] if terminal["op"] == "jump" else []
        for target, arguments in targets:
            need(target in blocks and len(arguments) == len(blocks[target]["parameters"]),
                 "all complete branch arities retained")
    return dict(name=header.group(1), parameters=parameters(header.group(2)),
                entry=header.group(5), blocks=blocks, source=source)


class Model:
    def __init__(self, fields=None, negative=None):
        self.fields = fields or {}
        self.negative = symbol("NEGATIVE") if negative is None else negative
        self.calls = []

    def call(self, name, args):
        if name == "dptr":
            need(len(args) == 2, "whole abstract descriptor lookup signature")
            value = ("descriptor", args[1], 0)
        elif name == "getw":
            need(len(args) == 2 and isinstance(args[1],tuple)
                 and args[1][0] == "descriptor", "symbolic descriptor field only")
            value = self.fields.get(key(field(args[1][1],args[1][2])), field(args[1][1],args[1][2]))
        elif name == "f64subad_negate_seed":
            need(len(args) == 3, "whole original opaque negate signature")
            value = self.negative
        elif name in ("typed_autograd217_gradient_structure", "so_version_live"):
            value = ("opaque_result", name, tuple(args))
        else:
            raise ValueError("unsupported call in the bounded source interpreter: " + name)
        self.calls.append(dict(function=name, arguments=list(args), returned=value,
                               actual_call_executed=False))
        return value


def block(function, name, arguments, model):
    source = function["blocks"][name]
    need(len(arguments) == len(source["parameters"]), "whole source block parameter binding")
    env = dict(zip((n for n,k in source["parameters"]),arguments))
    trace = []
    for instruction in source["instructions"]:
        name, kind, op, attrs = (instruction[k] for k in ("name","kind","op","attrs"))
        need(name not in env and all(n in env for n in instruction["args"]), "original SSA operand availability")
        args = [env[n] for n in instruction["args"]]
        if op == "const":
            need(not args and set(attrs) == {"value"} and type(attrs["value"]) is int,
                 "whole literal integer constant")
            value = attrs["value"]
        elif op == "call":
            need(set(attrs) == {"function"}, "whole original call metadata")
            value = model.call(attrs["function"],args)
        elif op == "int.add.wrap":
            need(not attrs and len(args) == 2 and type(args[1]) is int, "only exact constant field offset addition")
            if isinstance(args[0],tuple) and args[0][0] == "descriptor":
                value = ("descriptor",args[0][1],(args[0][2]+args[1])&((1<<64)-1))
            else:
                need(type(args[0]) is int, "no unmodelled integer/address arithmetic")
                value=(args[0]+args[1])&((1<<64)-1)
        elif op == "bit.or":
            need(not attrs and len(args) == 2, "whole original bitwise-or operation")
            value=word_or(*args)
        elif op.startswith("compare."):
            need(not attrs and len(args) == 2, "whole original comparison")
            value=compare(op.split(".",1)[1],*args)
        elif op in ("bool.and","bool.or"):
            need(not attrs and len(args) == 2, "whole original boolean operation")
            value=boolean(op.split(".",1)[1],*args)
        elif op == "select":
            need(not attrs and len(args) == 3, "whole original select")
            value = args[1] if args[0] is True else args[2] if args[0] is False else ("select",*args)
        else:
            raise ValueError("uninterpreted opcode in the selected bounded blocks: " + op)
        if type(value) is int:
            need(kind == "u64" and 0 <= value < 1<<64, "exact unsigned word value")
        if type(value) is bool:
            need(kind == "bool", "exact boolean result")
        env[name] = value
        trace.append(dict(source=instruction["source"], result=value))
    terminal=source["terminal"]
    def destination(row):
        target,names_=row
        need(all(n in env for n in names_), "whole terminal argument availability")
        return dict(block=target,arguments=[env[n] for n in names_])
    if terminal["op"] == "branch":
        result=dict(op="branch",condition=env[terminal["condition"]],
                    yes=destination(terminal["yes"]),no=destination(terminal["no"]))
    elif terminal["op"] == "jump":
        result=dict(op="jump",target=destination(terminal["target"]))
    else:
        result=dict(op="ret",values=[env[n] for n in terminal["args"]])
    return dict(name=source["name"],source_block=source["source"],terminal=result,trace=trace)


def word(value, assignments):
    if type(value) is int:
        return value
    if key(value) in assignments:
        return assignments[key(value)]
    if isinstance(value,tuple) and value[0] == "word_or":
        left,right=word(value[1],assignments),word(value[2],assignments)
        return None if left is None or right is None else left|right
    return None


def evaluate(condition, assignments=None, other_atoms=None):
    assignments,other_atoms=assignments or {},other_atoms or {}
    if type(condition) is bool:
        return condition
    op=condition[0]
    if op in ("and","or"):
        values=[evaluate(x,assignments,other_atoms) for x in condition[1]]
        return all(values) if op == "and" else any(values)
    need(op == "compare", "closed integer predicate expression")
    left,right=word(condition[2],assignments),word(condition[3],assignments)
    if left is not None and right is not None:
        return compare(condition[1],left,right)
    need(key(condition) in other_atoms, "every remaining original predicate is explicitly bound")
    return other_atoms[key(condition)]


def comparisons(expression):
    if type(expression) is bool:
        return {}
    if expression[0] == "compare":
        return {key(expression):expression}
    need(expression[0] in ("and","or"), "predicate consists only of source boolean operations")
    result={}
    for item in expression[1]:
        result.update(comparisons(item))
    return result


def contains(expression, term):
    if expression == term:
        return True
    return isinstance(expression,(tuple,list)) and any(contains(x,term) for x in expression)


def partition_uses(expression, policy):
    """Prove each policy word is only compared for equality to its exact class literals."""
    atoms=comparisons(expression);uses={key(term):set() for term,_ in policy}
    others={}
    for name,atom in atoms.items():
        selected=[term for term,_ in policy if contains(atom,term)]
        if not selected:
            others[name]=atom
            continue
        need(len(selected) == 1 and atom[1] == "eq", "only direct equality partitions")
        term=selected[0]
        if atom[2] == term and type(atom[3]) is int:
            literal=atom[3]
        elif atom[3] == term and type(atom[2]) is int:
            literal=atom[2]
        else:
            raise ValueError("policy value used outside its declared equality partition")
        uses[key(term)].add(literal)
    rows=[]
    for term,literals in policy:
        need(uses[key(term)] == set(literals), "whole comparison literal census")
        rows.append(dict(word=term, tested_literals=sorted(literals),
            other_class=dict(unsigned_min=0,unsigned_max=(1<<64)-1,excluding=sorted(literals)),
            exhaustive_classes=True))
    return rows,others


def separate_other_conjunction(expression, others):
    """Every non-policy predicate remains a positive top-level conjunction."""
    items=list(expression[1]) if isinstance(expression,tuple) and expression[0] == "and" else [expression]
    for atom in others.values():
        need(atom in items, "all original non-policy predicates are retained as required conjuncts")
        items.remove(atom)
    policy=boolean("and",*items)
    need(not any(name in comparisons(policy) for name in others), "no residual unbound non-policy branch")
    return policy


def route(function, first, arguments, model, stops, assignments=None):
    path=[];records=[];current=first;args=arguments
    for _ in range(12):
        if current in stops:
            return dict(terminal=current,arguments=args,path=path,blocks=records,calls=model.calls)
        need(current not in path, "selected route is acyclic")
        path.append(current)
        result=block(function,current,args,model);records.append(result)
        terminal=result["terminal"]
        need(terminal["op"] in ("branch","jump"), "only source branches before the declared cutpoint")
        selected=terminal["target"] if terminal["op"] == "jump" else terminal["yes"] if evaluate(terminal["condition"],assignments) else terminal["no"]
        current,args=selected["block"],selected["arguments"]
    raise ValueError("selected finite route did not reach an original cutpoint")
