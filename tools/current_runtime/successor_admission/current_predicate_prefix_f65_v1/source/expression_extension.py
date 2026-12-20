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
