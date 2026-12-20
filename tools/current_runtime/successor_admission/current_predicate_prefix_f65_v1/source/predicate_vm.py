"""Evaluate explicitly admitted HIA guard paths; never execute tensor kernels.

The caller supplies the complete actual bodies and a closed set of read-only
primitive handlers. Unknown calls and all writes fail closed. Concrete cases
are path witnesses only; each source-domain proof must separately justify its
complete input partition and check the entire bodies against their source pins.
"""
from dataclasses import dataclass
import hashlib
import json
import re

U64_MAX = (1 << 64) - 1
ASSIGN = re.compile(r'  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?\n')
EDGE = re.compile(r'  (?:jump ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)|branch ([A-Za-z_][A-Za-z0-9_]*) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\))\n')


def need(value, message):
    if not value:
        raise ValueError("bounded source guard: " + message)


@dataclass(frozen=True)
class Symbol:
    """An opaque original argument or return value, never a guessed integer."""
    name: str
    offset: int = 0
    minimum: int = 0
    maximum: int = U64_MAX

    def __post_init__(self):
        need(type(self.offset) is int and 0 <= self.offset <= U64_MAX
             and type(self.minimum) is int and type(self.maximum) is int
             and 0 <= self.minimum <= self.maximum <= U64_MAX,
             "explicit sound unsigned symbolic bounds")


def add(left, right):
    if type(left) is int and type(right) is int:
        return (left + right) & U64_MAX
    if type(left) is int:
        left, right = right, left
    need(isinstance(left, Symbol) and type(right) is int and 0 <= right <= U64_MAX,
         "constant offset of an opaque argument")
    lo, hi = left.minimum + right, left.maximum + right
    if lo > U64_MAX:
        lo, hi = lo & U64_MAX, hi & U64_MAX
    elif hi > U64_MAX:
        lo, hi = 0, U64_MAX
    return Symbol(left.name, (left.offset + right) & U64_MAX, lo, hi)


def compare(operation, a, b):
    if isinstance(a, Symbol) or isinstance(b, Symbol):
        if a == b:
            return operation in ("eq", "le", "ge")
        need(isinstance(a, Symbol) or type(a) is int, "unsigned symbolic comparison")
        need(isinstance(b, Symbol) or type(b) is int, "unsigned symbolic comparison")
        al, ah = (a.minimum, a.maximum) if isinstance(a, Symbol) else (a, a)
        bl, bh = (b.minimum, b.maximum) if isinstance(b, Symbol) else (b, b)
        if operation in ("eq", "ne"):
            if ah < bl or bh < al:
                return operation == "ne"
            if al == ah == bl == bh:
                return operation == "eq"
        elif operation == "lt":
            if ah < bl: return True
            if al >= bh: return False
        elif operation == "le":
            if ah <= bl: return True
            if al > bh: return False
        elif operation == "gt":
            return compare("lt", b, a)
        elif operation == "ge":
            return compare("le", b, a)
        raise ValueError("bounded source guard: comparison is not decided by the declared complete bounds")
    need(type(a) is type(b) and type(a) in (int, bool), "concrete comparison operands")
    return {"eq":a == b,"ne":a != b,"lt":a < b,"le":a <= b,"gt":a > b,"ge":a >= b}[operation]


def parse(body):
    need(type(body) is bytes and body.endswith(b"end\n"), "complete byte body")
    text = body.decode("ascii")
    header = re.fullmatch(r'fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(([A-Za-z_][A-Za-z0-9_]*)\)\n', text.splitlines(True)[0])
    need(header is not None, "complete declared function header")
    matches = list(re.finditer(r'^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)\n', text, re.M))
    need(matches and matches[0].start() == len(text.splitlines(True)[0]), "no unparsed function prefix")
    blocks = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text) - 4
        need(match[1] not in blocks, "unique block name")
        params = []
        for spelling in match[2].split(",") if match[2] else []:
            p = re.fullmatch(r'([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+)', spelling)
            need(p is not None, "complete typed block parameter")
            params.append(p[1])
        need(len(params) == len(set(params)), "unique block parameters")
        blocks[match[1]] = (params, text[match.end():end].splitlines(True))
    need(header[2] in blocks and text.count("\nblock ") == len(blocks), "complete block inventory")
    return header[1], header[2], blocks


class UndecidedBoolean:
    """Either truth value, without choosing a branch or a word."""
    pass

# Cache only complete, immutable parsed source bodies; no execution state is shared.
from functools import lru_cache as _source_lru_cache
from types import MappingProxyType as _source_readonly_mapping
_complete_original_parse=parse
@_source_lru_cache(maxsize=8192)
def parse(body):
    name,entry,blocks=_complete_original_parse(body)
    return name,entry,_source_readonly_mapping({label:(tuple(params),tuple(lines)) for label,(params,lines) in blocks.items()})

_complete_original_compare=compare
def compare(operation,a,b):
    try:return _complete_original_compare(operation,a,b)
    except ValueError as error:
        if str(error)!='bounded source guard: comparison is not decided by the declared complete bounds':raise
        return UndecidedBoolean()

def abstract_boolean(operation,args):
    need(all(type(x)is bool or isinstance(x,UndecidedBoolean)for x in args),'sound abstract Boolean operands')
    if operation=='bool.not':
        need(len(args)==1,'unary complement')
        return not args[0]if type(args[0])is bool else UndecidedBoolean()
    need(len(args)==2 and operation in('bool.and','bool.or'),'binary Boolean operator')
    if operation=='bool.and':
        return False if any(x is False for x in args)else True if all(x is True for x in args)else UndecidedBoolean()
    return True if any(x is True for x in args)else False if all(x is False for x in args)else UndecidedBoolean()


# Independent predicate expression domain. Frozen GuardVM is not modified.
@dataclass(frozen=True)
class PredicateWord:
    operation: str
    arguments: tuple
    minimum: int = 0
    maximum: int = U64_MAX
    def __post_init__(self):
        need(type(self.minimum) is int and type(self.maximum) is int
             and 0 <= self.minimum <= self.maximum <= U64_MAX,
             "sound predicate word bounds")

@dataclass(frozen=True)
class PredicateBoolean(UndecidedBoolean):
    operation: str
    arguments: tuple

_original_predicate_compare = compare
_original_predicate_add = add

def predicate_word_bounds(value):
    if type(value) is int:
        need(0 <= value <= U64_MAX, "unsigned concrete predicate word")
        return value, value
    need(isinstance(value, (Symbol, PredicateWord)),
         "explicit symbolic predicate word")
    return value.minimum, value.maximum

def predicate_serial(value):
    if isinstance(value, Symbol):
        return dict(symbol=value.name,offset=value.offset,
                    minimum=value.minimum,maximum=value.maximum)
    if isinstance(value, PredicateWord):
        return dict(expression=value.operation,arguments=predicate_serial(value.arguments),
                    minimum=value.minimum,maximum=value.maximum)
    if isinstance(value, PredicateBoolean):
        return dict(boolean_expression=value.operation,
                    arguments=predicate_serial(value.arguments),possible_values=[False,True])
    if isinstance(value, (list,tuple)):
        return [predicate_serial(x) for x in value]
    if isinstance(value, dict):
        return {k:predicate_serial(v) for k,v in value.items()}
    need(value is None or type(value) in (str,int,bool), "complete predicate serialization")
    return value

def compare(operation, a, b):
    need(operation in ("eq","ne","lt","le","gt","ge"), "exact comparison operator")
    if type(a) is bool or type(b) is bool:
        need(type(a) is type(b) is bool, "concrete Boolean comparison")
        return _original_predicate_compare(operation,a,b)
    al,ah = predicate_word_bounds(a)
    bl,bh = predicate_word_bounds(b)
    if a == b:
        return operation in ("eq","le","ge")
    if type(a) is int and type(b) is int:
        return _original_predicate_compare(operation,a,b)
    if operation in ("eq","ne"):
        if ah < bl or bh < al:
            return operation == "ne"
        if al == ah == bl == bh:
            return operation == "eq"
    elif operation == "lt":
        if ah < bl:return True
        if al >= bh:return False
    elif operation == "le":
        if ah <= bl:return True
        if al > bh:return False
    elif operation == "gt":
        return compare("lt",b,a)
    elif operation == "ge":
        return compare("le",b,a)
    return PredicateBoolean("compare."+operation,(a,b))

def abstract_boolean(operation,args):
    need(all(type(x) is bool or isinstance(x,PredicateBoolean) for x in args),
         "explicit Boolean expression operands")
    if operation=="bool.not":
        need(len(args)==1,"one complement operand")
        return not args[0] if type(args[0]) is bool else PredicateBoolean(operation,args)
    need(operation in ("bool.and","bool.or") and len(args)==2,
         "exact two-operand Boolean operation")
    if operation=="bool.and":
        if any(x is False for x in args):return False
        if all(x is True for x in args):return True
    else:
        if any(x is True for x in args):return True
        if all(x is False for x in args):return False
    if args[0] == args[1]:return args[0]
    return PredicateBoolean(operation,args)

def predicate_select(kind, condition, yes, no):
    need(kind in ("u64","u32","usize") and
         (type(condition) is bool or isinstance(condition,PredicateBoolean)),
         "typed pure predicate select")
    yl,yh=predicate_word_bounds(yes);nl,nh=predicate_word_bounds(no)
    bound=(1 << (32 if kind=="u32" else 64))-1
    need(yh<=bound and nh<=bound,"both select arms retain the exact result type")
    if type(condition) is bool:return yes if condition else no
    if yes==no:return yes
    return PredicateWord("select",(condition,yes,no),min(yl,nl),max(yh,nh))

def predicate_arithmetic(operation,args,kind,extra):
    need(kind in ("u64","u32","usize") and len(args)==2 and not extra,
         "typed complete predicate arithmetic")
    a,b=args;al,ah=predicate_word_bounds(a);bl,bh=predicate_word_bounds(b)
    need(kind in ("u64","usize"),"only original 64-bit arithmetic admitted")
    if operation in ("int.shl.checked","int.shr.checked"):
        need(type(b) is int and 0<=b<64,"proved exact shift count")
        if operation=="int.shl.checked":
            need((ah<<b)<=U64_MAX,"proved nonoverflowing checked left shift")
            lo,hi=al<<b,ah<<b
            if type(a) is int:return a<<b
        else:
            lo,hi=al>>b,ah>>b
            if type(a) is int:return a>>b
        return PredicateWord(operation,args,lo,hi)
    need(operation in ("int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or"),
         "closed exact word operation")
    if type(a) is int and type(b) is int:
        return {"int.add.wrap":lambda:(a+b)&U64_MAX,
                "int.sub.wrap":lambda:(a-b)&U64_MAX,
                "int.mul.wrap":lambda:(a*b)&U64_MAX,
                "bit.and":lambda:a&b,"bit.or":lambda:a|b}[operation]()
    if operation=="int.add.wrap":
        if isinstance(a,Symbol) and type(b) is int:return _original_predicate_add(a,b)
        if isinstance(b,Symbol) and type(a) is int:return _original_predicate_add(b,a)
        if a==0:return b
        if b==0:return a
        lo,hi=al+bl,ah+bh
        if hi>U64_MAX:lo,hi=0,U64_MAX
    elif operation=="int.sub.wrap":
        if b==0:return a
        if a==b:return 0
        lo,hi=al-bh,ah-bl
        if lo<0:lo,hi=0,U64_MAX
    elif operation=="int.mul.wrap":
        if a==0 or b==0:return 0
        if a==1:return b
        if b==1:return a
        lo,hi=al*bl,ah*bh
        if hi>U64_MAX:lo,hi=0,U64_MAX
    elif operation=="bit.and":
        if a==0 or b==0:return 0
        if a==b:return a
        if a==U64_MAX:return b
        if b==U64_MAX:return a
        lo,hi=0,min(ah,bh)
    else:
        if a==0:return b
        if b==0:return a
        if a==b:return a
        if a==U64_MAX or b==U64_MAX:return U64_MAX
        lo,hi=max(al,bl),U64_MAX
    return PredicateWord(operation,args,lo,hi)

def predicate_cast(kind,args,extra):
    need(len(args)==1 and extra=={"mode":"wrap"} and kind in ("u32","u64","usize"),
         "original explicit unsigned wrapping cast")
    value=args[0];lo,hi=predicate_word_bounds(value)
    mask=(1 << (32 if kind=="u32" else 64))-1
    if type(value) is int:return value & mask
    need(hi<=mask,"symbolic cast remains a proved no-loss identity")
    return value

def predicate_call_word(name,args,minimum=0,maximum=U64_MAX):
    return PredicateWord("normal-return:"+name,tuple(args),minimum,maximum)

class PredicateVM:
    def __init__(self, bodies, *, readers=None, inline=(), delegates=None, max_steps=4096):
        need(type(max_steps) is int and max_steps > 0, "finite path budget")
        self.bodies = dict(bodies)
        self.readers = dict(readers or {})
        self.inline = frozenset(inline)
        self.delegates = dict(delegates or {})
        need(not ({"putw", "so_uput", "atomic_uput", "reply_error", "terror"} & set(self.readers)),
             "known mutation primitives cannot be declared as read-only inputs")
        need(not (set(self.readers) & self.inline or set(self.readers) & set(self.delegates)
                  or self.inline & set(self.delegates)), "disjoint explicit call roles")
        need(all(name in self.bodies for name in self.inline), "every inline actual body present")
        self.max_steps = max_steps
        self.steps = 0
        self.calls = []
        self.path = []
        self.parsed = {}
        self.depth = 0
        self.predicate_selects = []

    def call(self, name, arguments):
        args = tuple(arguments)
        self.calls.append(dict(function=name, arguments=args))
        if name in self.readers:
            return self.readers[name](args)
        if name in self.delegates:
            return self.delegates[name](args)
        need(name in self.inline, "unadmitted call: " + name)
        return self.run(name, args)

    def run(self, name, arguments, *, entry=None):
        need(name in self.bodies, "actual function body present: " + name)
        if name not in self.parsed:
            self.parsed[name] = parse(self.bodies[name])
        actual_name, first, blocks = self.parsed[name]
        need(actual_name == name, "actual function name and complete body agree")
        self.depth += 1
        need(self.depth <= 128, "finite acyclic admitted call depth")
        try:
            block, incoming = first if entry is None else entry, tuple(arguments)
            while True:
                need(block in blocks, "declared target block")
                params, lines = blocks[block]
                need(len(params) == len(incoming), "exact block argument arity")
                values = dict(zip(params, incoming))
                self.path.append((name, block))
                if (name,block) in getattr(self,"terminal_blocks",frozenset()):
                    return ("unchanged-source-block-boundary",name,block,incoming)
                for position, line in enumerate(lines):
                    self.steps += 1
                    need(self.steps <= self.max_steps, "finite complete path budget")
                    ret = re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n', line)
                    if ret:
                        need(position == len(lines) - 1 and ret[1] in values, "one complete return terminator")
                        return values[ret[1]]
                    edge = EDGE.fullmatch(line)
                    if edge:
                        need(position == len(lines) - 1, "one complete block edge")
                        if edge[1]:
                            target, spelling = edge[1], edge[2]
                        else:
                            condition = values[edge[3]]
                            need(type(condition) is bool, "explicit boolean branch")
                            target, spelling = (edge[4], edge[5]) if condition else (edge[6], edge[7])
                        incoming = tuple(values[x] for x in spelling.split(",") if x)
                        block = target
                        break
                    match = ASSIGN.fullmatch(line)
                    need(match is not None, "complete explicitly parsed SSA instruction: " + line.strip())
                    target, kind, op = match[1], match[2], match[3]
                    need(target not in values, "one SSA definition per executed block")
                    args = tuple(values[x] for x in match[4].split(",") if x)
                    extra = json.loads(match[5]) if match[5] else {}
                    if op == "call":
                        need(set(extra) == {"function"}, "one explicit call target")
                        value = self.call(extra["function"], args)
                    elif op == "buffer.len":
                        need(kind == "usize" and len(args)==1 and not extra,"explicit native buffer extent read")
                        need(args[0] in self.buffer_lengths,"declared exact buffer extent")
                        value=self.buffer_lengths[args[0]]
                        need((type(value)is int and 0<=value<=U64_MAX)or(isinstance(value,Symbol)and 0<=value.minimum<=value.maximum<=U64_MAX),"complete unsigned buffer extent domain")
                    elif op == "const":
                        need(not args and kind in ("u64", "u32", "usize") and set(extra) == {"value"}
                             and type(extra["value"]) is int
                             and 0 <= extra["value"] < (1 << (32 if kind == "u32" else 64)),
                             "literal unsigned guard word")
                        value = extra["value"]
                    elif op.startswith("compare."):
                        need(kind == "bool" and len(args) == 2 and not extra, "pure binary comparison")
                        a, b = args
                        comparison = op.split(".")[1]
                        need(comparison in ("eq", "ne", "lt", "le", "gt", "ge"), "explicit comparison")
                        value = compare(comparison, a, b)
                    elif op in ("bool.and", "bool.or", "bool.not"):
                        need(kind == "bool" and len(args) == (1 if op == "bool.not" else 2) and not extra, "pure abstract boolean operation")
                        value = abstract_boolean(op,args)
                    elif op == "select":
                        need(len(args) == 3 and not extra, "pure select")
                        value = predicate_select(kind,*args)
                        self.predicate_selects.append(dict(function=name,block=block,instruction=line,arguments=args,result=value))
                    elif op == "int.add.wrap":
                        need(len(args) == 2 and not extra, "explicit guard offset addition")
                        value = predicate_arithmetic(op,args,kind,extra)
                    elif op in ("int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or", "int.shl.checked", "int.shr.checked"):
                        value = predicate_arithmetic(op,args,kind,extra)
                    elif op == "int.cast":
                        value = predicate_cast(kind,args,extra)
                    else:
                        raise ValueError("bounded source guard: unadmitted operation: " + op)
                    values[target] = value
                else:
                    raise ValueError("bounded source guard: missing block terminator")
        finally:
            self.depth -= 1

    def evidence(self):
        def serial(value):
            if isinstance(value,(PredicateWord,PredicateBoolean)):
                return predicate_serial(value)
            if isinstance(value, Symbol):
                return dict(symbol=value.name, offset=value.offset, minimum=value.minimum, maximum=value.maximum)
            if isinstance(value, (tuple, list)):
                return [serial(x) for x in value]
            if isinstance(value, dict):
                return {k:serial(v) for k,v in value.items()}
            return value
        return dict(steps=self.steps, actual_body_sha256={n:hashlib.sha256(self.bodies[n]).hexdigest() for n in self.parsed},
                    blocks=[list(x) for x in self.path], calls=serial(self.calls),
                    tensor_computation_executed=False, concrete_guard_witness_only=True,
                    independent_expression_domain=True,pure_selects=predicate_serial(self.predicate_selects))

# Explicit adapter used only by the independent predicate component.
GuardVM = PredicateVM
DOMAIN_SCHEMA = "heptatorch.predicate.exact-expression-domain.v1"
