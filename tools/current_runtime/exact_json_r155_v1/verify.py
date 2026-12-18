#!/usr/bin/env python3
"""Pure-data acceptance of exact_json and one completed reference JSON file."""
import argparse,ast,collections,copy,decimal,enum,hashlib,importlib.util,json,stat,sys
from pathlib import Path

AUDIT=dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("pure data acceptance cannot start a process")
    if event.startswith("socket."):
        AUDIT["network_attempts"]+=1
        raise RuntimeError("pure data acceptance cannot use a network")
    if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
        AUDIT["Torch_import_attempts"]+=1
        raise RuntimeError("pure data acceptance cannot import Torch")
sys.addaudithook(audit)

def need(ok,message):
    if not ok:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):
    return (json.dumps(value,ensure_ascii=True,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary data input")
    raw=path.read_bytes()
    after=path.lstat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable complete data input")
    return raw
def oracle(value,pretty):
    options=dict(ensure_ascii=True,sort_keys=True,allow_nan=False)
    if pretty:
        options["indent"]=2
    else:
        options["separators"]=(",",":")
    return json.dumps(value,**options).encode("ascii")
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--helper",type=Path,required=True)
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--config-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure data acceptance")
    config_raw=read(a.config)
    need(pin(config_raw)["sha256"]==a.config_sha256,"whole frozen data config")
    config=json.loads(config_raw)
    helper_raw=read(a.helper)
    need(pin(helper_raw)=={k:config["helper"][k] for k in ("bytes","sha256")},"whole frozen exact_json helper")
    need(hashlib.sha1(b"blob "+str(len(helper_raw)).encode()+b"\0"+helper_raw).hexdigest()==config["helper"]["blob"],"original helper Git object")
    tree=ast.parse(helper_raw)
    need(not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="float" for n in ast.walk(tree)),"helper has no float conversion call")
    spec=importlib.util.spec_from_file_location("exact_json_frozen_data_helper",a.helper)
    codec=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(codec)
    layouts=[]
    def layout(label,value):
        for pretty in (False,True):
            wanted=oracle(value,pretty)
            actual=codec.encode(value,pretty=pretty)
            need(type(actual) is bytes and actual==wanted,"complete standard json.dumps layout "+label)
            need(not actual.endswith(b"\n"),"API does not add a trailing LF")
            layouts.append(dict(label=label,pretty=pretty,expected=pin(wanted),actual=pin(actual),byte_identical=True))
    class Number(enum.IntEnum):
        TWO=2
    class DifferentRepr(int):
        def __repr__(self):
            return "not-the-number-representation"
    ordinary=[
        None,True,False,0,-1,2**53+1,-(2**127)+7,int("9"*500),
        "",'"\\/\b\f\n\r\t',"\x00\x1f","Unicode: \u4e2d\u6587 \u03c0 \U0001f680",
        "\u2028\u2029","\ud800","\udfff",[],{},[[],{},[None]],(),
        {"z":1,"a":2,"\u00e9":"accent","\U0001f680":"rocket","aa":None},
        {2:"two",10:"ten",-1:"negative"},{None:"none"},{True:"yes"},{False:"no"},
        {"tuple":(1,"two",{"empty":[]})},Number.TWO,DifferentRepr(17),
    ]
    for i,value in enumerate(ordinary):
        layout("ordinary-%02d"%i,value)
    shared={"nested":[1,[],{"x":"\u4e2d"}]}
    layout("shared-container-is-not-a-cycle",[shared,shared])
    for i in range(64):
        value={"z":[ordinary[i%len(ordinary)],{"x":i,"empty":[]}],"a":{"index":i,"negative":-i,"unicode":"\u03bb"+str(i)},"empty":{}}
        layout("nested-%02d"%i,value)
    decimal_tokens=[
        "0.0","-0.0","0e0","-0e+0","0.000e-00","-0.000E+000",
        "1.0","1.2300","1e0","1E+000","1e+003","1E-003","-12.3400e+0005",
        "0.1000000000000000000000000000000001",
        "1234567890123456789012345678901234567890.01234567890123456789",
        "9007199254740993.0","-9007199254740993.125",
        "1.7976931348623157e+308","4.9406564584124654e-324",
        "1e+4000","1e-100000","-1.000000000000000000000e+100000",
        "0E+999999","-0E-999999","1."+("0"*200)+"1",
    ]
    token_results=[]
    for i,token in enumerate(decimal_tokens):
        value=codec.parse(token)
        need(type(value) is codec.TokenDecimal and isinstance(value,decimal.Decimal),"decimal subclass, never a binary float")
        need(value.token==token and value.as_tuple()==decimal.Decimal(token).as_tuple(),"entire original token/coefficient/exponent/sign")
        need(codec.encode(value)==token.encode("ascii"),"unchanged scalar numeric token")
        graph={"z":[value,{"n":value}],"a":value}
        marker="__exact_json_number_%03d__"%i
        shape={"z":[marker,{"n":marker}],"a":marker}
        outputs={}
        for pretty in (False,True):
            quoted=json.dumps(marker).encode("ascii")
            template=oracle(shape,pretty)
            need(template.count(quoted)==3,"independent standard-layout placeholder census")
            wanted=template.replace(quoted,token.encode("ascii"))
            actual=codec.encode(graph,pretty=pretty)
            need(actual==wanted,"standard layout with unrounded original token")
            again=codec.parse(actual)
            need(all(x.token==token for x in (again["a"],again["z"][0],again["z"][1]["n"])),"all original tokens survive nested reparse")
            outputs["pretty" if pretty else "compact"]=pin(actual)
        need(copy.copy(value) is value and copy.deepcopy(value) is value,"immutable decimal copy")
        need(codec.encode(copy.deepcopy(graph),pretty=True)==codec.encode(graph,pretty=True),"deepcopy preserves every decimal token")
        with decimal.localcontext() as context:
            context.prec=1
            context.Emax=9
            context.Emin=-9
            contextual=codec.parse(token)
            need(contextual.as_tuple()==value.as_tuple() and codec.encode(contextual)==token.encode("ascii"),"context precision and exponent limits do not round source token")
        token_results.append(dict(token=token,decimal_tuple=dict(sign=value.as_tuple().sign,digits=list(value.as_tuple().digits),exponent=value.as_tuple().exponent),outputs=outputs,whole_token_preserved=True,low_precision_context_exact=True))
    integers=[0,1,-1,2**53+1,2**127+1,-(2**127+1),int("8"*500)]
    integer_results=[]
    for value in integers:
        raw=str(value).encode("ascii")
        actual=codec.parse(raw)
        need(type(actual) is int and actual==value and codec.encode(actual)==raw,"whole unbounded Python integer")
        integer_results.append(dict(token=raw.decode(),whole_token=pin(raw),python_int=True))
    need(type(codec.parse("-0")) is int and codec.encode(codec.parse("-0"))==b"0","explicit standard integer -0 normalization")
    need(codec.encode(codec.parse(" \n -0.0 \t"))==b"-0.0","JSON whitespace is separate from the decimal token")
    need(codec.parse(b'{"text":"\\u4e2d","n":9007199254740993}')=={"text":"\u4e2d","n":9007199254740993},"exact UTF8/Unicode input and large integer")
    rejected=[]
    def refuses(label,fn,types=(ValueError,TypeError)):
        try:
            fn()
        except types as error:
            rejected.append(dict(label=label,rejected=True,error_type=type(error).__name__,message=str(error)))
            return
        raise ValueError("negative control accepted: "+label)
    invalid_json=[
        ("duplicate-key",'{"x":0,"x":1}'),
        ("nested-duplicate",'{"a":{"x":0,"x":1}}'),
        ("escaped-equivalent-key",r'{"a":0,"\u0061":1}'),
        ("NaN","NaN"),("Infinity","Infinity"),("minus-Infinity","-Infinity"),
        ("nested-NaN",'{"x":[NaN]}'),("trailing-comma",'{"x":1,}'),
        ("leading-zero","01.0"),("missing-fraction","1."),("incomplete-exponent","1e"),
        ("unescaped-control",'"a\nb"'),
    ]
    for label,raw in invalid_json:
        refuses("parse-"+label,lambda raw=raw:codec.parse(raw))
    invalid_tokens=["NaN","Infinity","-Infinity","+1.0","01.2","1.",".1","1e","1e++1","1_0.0","0x1.0","1.0 "," 1.0","1","-0","1.0\n"]
    for token in invalid_tokens:
        refuses("decimal-token-"+repr(token),lambda token=token:codec.TokenDecimal(token))
    for label,value in (("finite",1.25),("NaN",float("nan")),("Infinity",float("inf")),("minus-Infinity",-float("inf"))):
        refuses("float-value-"+label,lambda value=value:codec.encode({"x":[value]}))
        refuses("float-constructor-"+label,lambda value=value:codec.TokenDecimal(value))
    refuses("float-key",lambda:codec.encode({1.25:"value"}))
    refuses("plain-Decimal",lambda:codec.encode(decimal.Decimal("1.25")))
    refuses("unsupported-object",lambda:codec.encode(object()))
    refuses("unsupported-key",lambda:codec.encode({(1,2):"value"}))
    refuses("pretty-requires-bool",lambda:codec.encode({},pretty=1))
    need(oracle({2:"two",10:"ten"},False)==codec.encode({2:"two",10:"ten"}),"original integer-key sort order")
    refuses("incomparable-key-types",lambda:codec.encode({1:"one","x":"letter"}))
    token_value=codec.parse("-0.0")
    refuses("immutable-token",lambda:setattr(token_value,"_json_token","1.0"),(AttributeError,))
    refuses("immutable-property",lambda:setattr(token_value,"token","1.0"),(AttributeError,))
    refuses("undeletable-token",lambda:delattr(token_value,"_json_token"),(AttributeError,))
    cyclic=[]
    cyclic.append(cyclic)
    refuses("list-cycle",lambda:codec.encode(cyclic))
    cyclic_dict={}
    cyclic_dict["self"]=cyclic_dict
    refuses("dict-cycle",lambda:codec.encode(cyclic_dict,pretty=True))
    reference_path=Path(config["reference"]["path"])
    reference_raw=read(reference_path)
    need(pin(reference_raw)=={k:config["reference"][k] for k in ("bytes","sha256")},"whole original 4475640-byte reference")
    reference=codec.parse(reference_raw)
    counts=collections.Counter()
    tokens=collections.Counter()
    def walk(value):
        if value is None:
            counts["nulls"]+=1
        elif type(value) is bool:
            counts["booleans"]+=1
        elif type(value) is int:
            counts["integers"]+=1
        elif type(value) is codec.TokenDecimal:
            counts["decimal_tokens"]+=1
            tokens[value.token]+=1
        elif isinstance(value,str):
            counts["strings"]+=1
        elif isinstance(value,list):
            counts["arrays"]+=1
            for item in value:
                walk(item)
        elif isinstance(value,dict):
            counts["objects"]+=1
            for key,item in value.items():
                need(type(key) is str,"original JSON key")
                walk(item)
        else:
            raise ValueError("non-exact value in original reference")
    walk(reference)
    need(counts["integers"]==config["expected_reference_integer_count"] and counts["decimal_tokens"]==config["expected_reference_decimal_token_count"],"entire original exact numeric-type census")
    pretty_raw=codec.encode(reference,pretty=True)+b"\n"
    compact_raw=codec.encode(reference)
    pretty_after_compact=codec.encode(codec.parse(compact_raw),pretty=True)+b"\n"
    need(pretty_after_compact==pretty_raw,"entire compact parse to pretty roundtrip")
    identical=pretty_raw==reference_raw
    difference=None
    if not identical:
        index=next((i for i,(left,right) in enumerate(zip(reference_raw,pretty_raw)) if left!=right),min(len(reference_raw),len(pretty_raw)))
        difference=dict(offset=index,original_hex=reference_raw[index:index+24].hex(),encoded_hex=pretty_raw[index:index+24].hex())
    need(read(reference_path)==reference_raw and read(a.helper)==helper_raw and read(a.config)==config_raw,"original input and frozen code unchanged")
    need(AUDIT==dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0) and "torch" not in sys.modules,"pure data-only execution")
    need(not a.output.exists(),"fresh bounded acceptance directory")
    a.output.mkdir(mode=0o700,parents=True)
    (a.output/"reference-pretty.json").write_bytes(pretty_raw)
    (a.output/"reference-compact.json").write_bytes(compact_raw)
    need(read(a.output/"reference-pretty.json")==pretty_raw and read(a.output/"reference-compact.json")==compact_raw,"whole generated bytes reread")
    details=dict(standard_layout_cases=layouts,decimal_token_cases=token_results,integer_cases=integer_results,rejected_controls=rejected,original_reference_typed_counts=dict(counts),original_reference_decimal_token_population=dict(tokens))
    details_raw=encoded(details)
    (a.output/"complete-test-results.json").write_bytes(details_raw)
    report=dict(schema="heptatorch.exact-json.pure-data-acceptance.r155.v1",
        status="PASS_EXACT_JSON_AND_COMPLETE_REFERENCE_PRETTY_ROUNDTRIP" if identical else "PASS_CODEC_TESTS_REFERENCE_LAYOUT_DIFFERENT",
        helper=pin(helper_raw),standard_json_layout_comparisons=len(layouts),
        decimal_tokens=len(token_results),decimal_layout_comparisons=2*len(token_results),
        large_integer_cases=len(integer_results),rejected_controls=len(rejected),
        source_tokens_preserved=True,duplicate_and_nonfinite_values_rejected=True,
        binary_float_values_and_keys_rejected=True,plain_Decimal_without_source_token_rejected=True,
        immutable_copy_and_deepcopy=True,low_precision_context_preserved=True,
        output_has_automatic_trailing_LF=False,
        reference_source=config["reference"],reference_original=pin(reference_raw),
        reference_pretty_plus_LF=pin(pretty_raw),reference_compact=pin(compact_raw),
        reference_pretty_plus_LF_byte_identical=identical,
        reference_first_difference=difference,reference_compact_to_pretty_byte_identical=True,
        reference_integer_count=counts["integers"],reference_decimal_count=counts["decimal_tokens"],
        all_original_inputs_unchanged=True,project_reader_or_native_Torch_observer_executed=False,
        host_numeric_expected_tensor_values_computed=False,process_or_network_started=False,
        complete_results=pin(details_raw),audit=AUDIT,python=sys.version.split()[0])
    report_raw=encoded(report)
    (a.output/"report.json").write_bytes(report_raw)
    print(json.dumps(dict(status=report["status"],report=pin(report_raw),standard_layout_comparisons=len(layouts),decimal_token_cases=len(token_results),rejected_controls=len(rejected),reference_pretty_plus_LF_byte_identical=identical,reference=pin(pretty_raw),audit=AUDIT),sort_keys=True),flush=True)

if __name__=="__main__":
    main()
