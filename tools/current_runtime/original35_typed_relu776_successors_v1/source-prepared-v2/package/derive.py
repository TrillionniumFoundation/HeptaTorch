#!/usr/bin/env python3
"""Derive a finite typed-ReLU observer successor without changing any frozen reference."""
import argparse,ast,copy,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def need(v,m):
    if not v:raise ValueError(m)
def functions(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
class Derive:
    def __init__(self,raw):self.before=raw.decode();self.value=self.before;self.edits=[]
    def replace(self,a,b,label,count=1):
        need(count>0 and a!=b and self.value.count(a)==count,"unique whole edit: "+label)
        self.value=self.value.replace(a,b,count);self.edits.append(dict(before=a,after=b,count=count,label=label))
    def whole(self,name,body,label):
        old=functions(self.value.encode())[name].decode()
        self.replace(old,body.rstrip()+"\n",label)
    def recipe(self,schema):
        after=self.value
        for row in reversed(self.edits):
            need(after.count(row["after"])==row["count"],"inverse count: "+row["label"])
            after=after.replace(row["after"],row["before"],row["count"])
        need(after==self.before,"whole exact inverse")
        a,b=functions(self.before.encode()),functions(self.value.encode())
        return dict(schema=schema,original=pin(self.before.encode()),derived=pin(self.value.encode()),edits=self.edits,
            changed_functions=[k for k in a if a[k]!=b.get(k)],removed_functions=sorted(set(a)-set(b)),
            new_functions=sorted(set(b)-set(a)),whole_file_inverse_exact=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    out=a.output.absolute();need(not out.exists(),"new source package")
    index=json.loads((HERE/"basis-index.json").read_bytes());basis={}
    for name,want in index.items():
        p=HERE/"basis"/name;b=p.read_bytes();need(pin(b)==want,"whole fixed source "+name);basis[name]=b
    need(len(basis)==55,"complete frozen basis population")
    files={"basis/"+name:body for name,body in basis.items()}
    files["basis-index.json"]=(HERE/"basis-index.json").read_bytes()
    files["derive.py"]=Path(__file__).read_bytes()
    for name,old in {"basis-selected-typed-relu.py":"basis-selected-typed-relu.py",
        "basis-typed-relu-cases.py":"basis-typed-relu-cases.py",
        "basis-factory-native.py":"basis-factory-native.py",
        "basis-semantic-half-neg.py":"basis-wide405/basis-semantic-half-neg.py",
        "basis-wide405-coordinator.py":"basis-wide405/run.py",
        "basis-original35-qualifier.py":"basis-wide405/basis-original35-qualifier.py",
        "basis-process.py":"basis-wide405/basis-process.py"}.items():files[name]=basis[old]
    factory=Derive(basis["basis-factory-native.py"])
    factory.replace("HERE = Path(__file__).resolve().parent",
        'HERE = Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate/tests/original35_half_grad_factory_control")',
        "read original unchanged full24 constructor contract at its actual source")
    oldslots='''        ("half_neg",369):(5,"successor-unsupported-half5-neg","003c0080"),
        ("half_neg",370):(6,"successor-unsupported-half6-neg","803f0080"),
        ("wide_neg",404):(4,"successor-unsupported-F64-neg","000000000000f03f0000000000000080"),'''
    newslots='''        ("typed_relu",774):(5,"relu-successor-unsupported-half5-neg","003c0080"),
        ("typed_relu",775):(6,"relu-successor-unsupported-half6-neg","803f0080"),
        ("typed_relu",404):(4,"relu-successor-unsupported-F64-neg","000000000000f03f0000000000000080"),'''
    factory.replace(oldslots,newslots,"three exact typed-ReLU slots; no forged negation row")
    factory.replace('original_spec["operation"] == "neg"','original_spec["operation"] == "relu"',"actual complete ReLU recipe")
    factory.replace("negation","primary_result","explicit role of the separately live ReLU result",factory.value.count("negation"))
    factory.replace("negated","primary_value","same complete retained second Tensor",factory.value.count("negated"))
    files["factory.py"]=factory.value.encode()
    files["factory-inverse.json"]=enc(factory.recipe("heptatorch.typed-relu776.factory-whole-inverse.v1"))

    driver=Derive(basis["basis-selected-typed-relu.py"])
    driver.replace("ROOT=Path(__file__).resolve().parents[2]",
        'ROOT=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")',
        "actual immutable original repository; source in separate namespace")
    driver.replace("    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/'report.json')),\n"
        "        unary_successors=unary_successors,f64_sqrt_successors=f64_sqrt_successors)",
        "    extra=module(Path(__file__).with_name('successors.py'),'typedrelu776_explicit_successors',inputs.bind)\n"
        "    extra_reference=extra.read_reference(inputs)\n"
        "    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/'report.json')),\n"
        "        unary_successors=unary_successors,f64_sqrt_successors=f64_sqrt_successors,\n"
        "        explicit_successors_helper=extra,explicit_successors_reference=extra_reference)",
        "bind all original reference checks then three complete companion references")
    driver.replace("    controls=0\n","    controls=0;f64_unary_successors=[];factory_successors=[]\n","separate exact control observations")
    driver.replace("""            else:
                refused,_,_,_=n.issue(n.wire.packet([(3,operation,source)]))
                n.check('unimplemented typed unary remains an explicit refusal',refused,7)""",
        """            elif spec['input']['dtype']==4 and operation in (12,13,14,15):
                f64_unary_successors.append(n.reference['explicit_successors_helper'].compare_unary(
                    n,row,source,result,generator,n.reference['explicit_successors_reference']['unary'],operation))
            else:
                refused,_,_,_=n.issue(n.wire.packet([(3,operation,source)]))
                n.check('unimplemented typed unary remains an explicit refusal',refused,7)""",
        "only four F64 unary slots; existing ten Half and one F64 sqrt successors unchanged")
    driver.replace("""        refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))
        n.check('typed requires-grad factory remains an explicit boundary',refused,5);controls+=1""",
        """        if spec['input']['dtype'] in (4,5,6):
            factory_successors.append(n.reference['explicit_successors_helper'].compare_factory(
                n,row,source,result,generator,factory_packet(n,spec['input'],requires=True),
                n.reference['explicit_successors_reference']['factory']))
        else:
            refused,_,_,_=n.issue(factory_packet(n,spec['input'],requires=True))
            n.check('typed requires-grad factory remains an explicit boundary',refused,5)
        controls+=1""","three exact floating factories; original I64 refusal remains")
    driver.replace("    allocation=None;elements=actual['numel']",
        "    allocation=None;elements=actual['numel']+sum(item['elements'] for item in f64_unary_successors)",
        "count actual separately observed unary values")
    driver.replace("        f64_sqrt_control_successors=f64_sqrt_successors)",
        "        f64_sqrt_control_successors=f64_sqrt_successors,\n"
        "        f64_unary_successors=f64_unary_successors,factory_successors=factory_successors)",
        "retain complete new control raw-observation records")
    driver.replace("    wire=load_wire(ROOT,inputs.bind);frames=checks=owners=elements=mappings=allocation_refusals=protocol_controls=0",
        "    f64_unary_successors=[];factory_successors=[]\n"
        "    wire=load_wire(ROOT,inputs.bind);frames=checks=owners=elements=mappings=allocation_refusals=protocol_controls=0",
        "pure replay accumulators")
    driver.replace("        mappings+=finish['mapping_reads'];protocol_controls+=observed['controls']",
        "        mappings+=finish['mapping_reads'];protocol_controls+=observed['controls']\n"
        "        f64_unary_successors.extend(observed['f64_unary_successors'])\n"
        "        factory_successors.extend(observed['factory_successors'])",
        "retain every replayed exact companion comparison")
    driver.replace("    inputs.recheck()\n    return dict(cases=776",
        "    explicit_proof=reference['explicit_successors_helper'].qualify(\n"
        "        reference['explicit_successors_reference'],f64_unary_successors,factory_successors,build,inputs)\n"
        "    inputs.recheck()\n    return dict(cases=776",
        "all four unary and three factory controls must pass after full776 replay")
    driver.replace("        full_project_status='HOLD',host_expected_values_computed=False)",
        "        full_project_status='HOLD',host_expected_values_computed=False,\n"
        "        explicit_unary_factory_control_successors=explicit_proof)",
        "separate finite successor qualification")
    driver.replace("        report.update(source_sha256=built['source_sha256'],native_sha256=built['native_sha256'])",
        "        report.update(source_sha256=built['source_sha256'],native_sha256=built['native_sha256'])\n"
        "        extra=module(Path(__file__).with_name('successors.py'),'typedrelu776_explicit_source',inputs.bind)\n"
        "        report['explicit_successor_source_proof']=extra.admit(build,inputs)",
        "whole original source and new control admission before any native process")
    files["derived-typed-relu.py"]=driver.value.encode()
    recipe=driver.recipe("heptatorch.typed-relu776.whole-consumer-inverse.v1")
    recipe.update(original_case_count=776,original_control_count=90,original_allocation_refusals=4,
        original_expected_unary_status=7,original_expected_factory_status=5,original108_109_controls_unchanged=True)
    files["run-inverse.json"]=enc(recipe)

    helper=Derive(basis["basis-wide405/successors.py"])
    helper.replace('"""Four exact Wide405 unary slots and one factory slot, with full original owner checks."""',
        '"""Seven exact typed-ReLU control successors; all original776 values and owner predicates remain."""',
        "finite successor scope")
    helper.replace('FACTORY_SHA="bef285bc4a2acf9d7daf5f09527aa04b34e9d8737006abd39d0672fdc1fe36a2"',
        'FACTORY_SHA="bef285bc4a2acf9d7daf5f09527aa04b34e9d8737006abd39d0672fdc1fe36a2"\n'
        'HALF_FACTORY_SHA="72825d76e463ad259177e7e556e407a82878e8180fd58f589bc00c82f3e21523"',
        "fixed actual Half2 companion identity")
    for x,y in [("wide405","typedrelu776"),("Wide405","TypedReLU776"),
        ("basis-selected-wide-neg.py","basis-selected-typed-relu.py"),("derived-wide-neg.py","derived-typed-relu.py"),
        ('ORIGINAL/"tests/wide_neg/run.py"','ORIGINAL/"tests/typed_relu/run.py"'),
        ('ORIGINAL/"tests/wide_neg/cases.py"','ORIGINAL/"tests/typed_relu/cases.py"'),
        ("basis-wide-cases.py","basis-typed-relu-cases.py"),
        ("basis-half371-coordinator.py","basis-wide405-coordinator.py"),
        ("whole original405","whole original776"),("all405 original recipes","all776 original recipes")]:
        helper.replace(x,y,"explicit original776 source binding "+x,helper.value.count(x))
    helper.whole("factory_native",'''def factory_native(inputs):
    return module(HERE/"factory.py","typedrelu776_complete_factory_native",inputs,
                  "'''+sha(files["factory.py"])+'''")
''',"complete independently derived three-slot factory helper")
    old=functions(helper.value.encode())["compare_unary"].decode()
    unary=Derive(old.encode())
    unary.replace("negation","primary_result","retained primary ReLU Tensor role",unary.value.count("negation"))
    unary.replace("negated","primary_value","unchanged separately live ReLU value",unary.value.count("negated"))
    helper.whole("compare_unary",unary.value,"complete unary comparator with explicit ReLU role")
    donor_recipe=json.loads(basis["basis-wide405/comparator-inverse.json"])
    old_cmp=functions(basis["basis-wide405/successors.py"])["compare_unary"].rstrip()
    need(sha(old_cmp)==donor_recipe["derived_function_sha256"],"full original Wide4 comparator identity")
    comparator=copy.deepcopy(donor_recipe)
    comparator["schema"]="heptatorch.typed-relu776.complete-owner-comparator-inverse.v1"
    comparator["intermediate_wide_function_sha256"]=sha(old_cmp)
    comparator["derived_function_sha256"]=sha(unary.value.encode().rstrip())
    comparator["edits"]+=unary.edits
    files["comparator-inverse.json"]=enc(comparator)
    helper.whole("read_reference",(HERE/"read-reference-body.py.txt").read_text(),"whole unchanged readers and exact typed recipe crosswalk")
    helper.whole("compare_factory",'''def compare_factory(n,row,source,result,generator,request,reference):
    require(row["index"] in (404,774,775),"one of three exact original typed-ReLU factory controls")
    helper=sys.modules["typedrelu776_complete_factory_native"]
    selected=reference["f64"]if row["index"]==404 else reference["half"]
    return helper.compare(n,row,source,result,generator,request,selected,"typed_relu")
''',"explicit original typed row; no surrogate negation metadata")
    helper.whole("qualify",(HERE/"qualify-body.py.txt").read_text(),"three exact factory and four exact unary records after full776 replay")
    marker='    return dict(consumer_inverse=proof,comparator_inverse=comparator,coordinator_inverse=coordinator)'
    appended='''    factoryproof=json.loads(inputs.bind(HERE/"factory-inverse.json"))
    oldfactory=inputs.bind(HERE/"basis-factory-native.py",factoryproof["original"]["sha256"])
    newfactory=inputs.bind(HERE/"factory.py",factoryproof["derived"]["sha256"])
    restored=newfactory
    for edit in reversed(factoryproof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"whole factory helper inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==oldfactory,"complete original factory owner and lifetime helper restored")
    selfproof=json.loads(inputs.bind(HERE/"helper-inverse.json"))
    oldhelper=inputs.bind(HERE/"basis/basis-wide405/successors.py",selfproof["original"]["sha256"])
    newhelper=inputs.bind(Path(__file__).resolve(),selfproof["derived"]["sha256"])
    restored=newhelper
    for edit in reversed(selfproof["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        require(restored.count(b)==edit["count"],"whole reference and source helper inverse count")
        restored=restored.replace(b,a,edit["count"])
    require(restored==oldhelper,"complete previous admission and reference helper restored")
    lineage=module(HERE/"lineage.py","typedrelu776_actual_selected_lineage",inputs)
    ancestry=lineage.verify(inputs,ORIGINAL,old)
    return dict(consumer_inverse=proof,comparator_inverse=comparator,coordinator_inverse=coordinator,
                factory_inverse=factoryproof,helper_inverse=selfproof,actual_selected_lineage=ancestry)'''
    helper.replace(marker,appended,"whole factory and helper inverse mandatory on every admission")
    helper.replace("PASS_COMPLETE_WIDE405_SOURCE_AND_EXPLICIT_CONTROL_INVERSES_ONLY",
        "PASS_COMPLETE_TYPED_RELU776_SOURCE_AND_EXPLICIT_CONTROL_INVERSES_ONLY","source-only explicit status")
    files["successors.py"]=helper.value.encode()
    files["helper-inverse.json"]=enc(helper.recipe("heptatorch.typed-relu776.whole-helper-inverse.v1"))

    coordinator=Derive(basis["basis-wide405/run.py"])
    for x,y in [("Wide405","TypedReLU776"),("wide405","typedrelu776"),
        ("all original405","all original776"),("original776/46/2","original776/90/4"),
        ("derived-wide-neg.py","derived-typed-relu.py"),
        ('"wide_neg"','"typed_relu"')]:
        coordinator.replace(x,y,"finite original776 coordinator binding "+x,coordinator.value.count(x))
    coordinator.replace("original_cases=405,original_controls=46,original_allocation_refusals=2",
        "original_cases=776,original_controls=90,original_allocation_refusals=4","unchanged original776 denominator")
    coordinator.replace('old["cases"]==405 and old["failures"]==["case-404"]',
        'old["cases"]==776 and old["failures"]==["case-404","case-774","case-775"]',"retain original exact three failures")
    old='''        typed=driver.relu_controls.read_reference(C3,Path(old["typed_relu_reference_directory"]),Path(old["typed_relu_reference_process_directory"]),inputs)
        need(reference["report_sha256"]==old["reference_sha256"] and typed["report_sha256"]==old["typed_relu_reference_sha256"],"all original frozen numerical observations")
        report["references"]=dict(negation=reference["report_sha256"],sqrt=reference["f64_sqrt_successors"]["report_sha256"],
            typed_relu=typed["report_sha256"],factory=reference["explicit_successors_reference"]["factory"]["report_sha256"],
            unary4=reference["explicit_successors_reference"]["unary"]["report_sha256"])'''
    new='''        need(reference["report_sha256"]==old["reference_sha256"],"complete unchanged original776 numerical observation")
        report["references"]=dict(typed_relu=reference["report_sha256"],
            original_half_unary10=reference["unary_successors"]["report_sha256"],
            original_f64_sqrt=reference["f64_sqrt_successors"]["report_sha256"],
            factory_f64=reference["explicit_successors_reference"]["factory"]["f64"]["report_sha256"],
            factory_half=reference["explicit_successors_reference"]["factory"]["half"]["report_sha256"],
            unary4=reference["explicit_successors_reference"]["unary"]["report_sha256"])'''
    coordinator.replace(old,new,"read original776 once and all three independent companion reference groups")
    coordinator.replace('''            "--reference-directory",old["reference_directory"],"--reference-execution",old["reference_process_directory"],
            "--typed-relu-reference-directory",old["typed_relu_reference_directory"],
            "--typed-relu-reference-execution",old["typed_relu_reference_process_directory"]]''',
        '''            "--reference-directory",old["reference_directory"],"--reference-execution",old["reference_process_directory"]]''',
        "exact original typed-ReLU CLI; frozen references are required in the actual invocation")
    coordinator.replace('actual["cases"]==405','actual["cases"]==776',"full native776 count")
    coordinator.replace('pure["cases"]==pure["native_sessions"]==405 and pure["protocol_controls"]==46',
        'pure["cases"]==pure["native_sessions"]==776 and pure["protocol_controls"]==90',"all776 physical sessions and90 original slots")
    coordinator.replace('pure["actual_allocation_refusals"]==2','pure["actual_allocation_refusals"]==4',"four original real allocation failures")
    coordinator.replace('["factory_cases"]==1','["factory_cases"]==3',"three exact factory successors")
    coordinator.replace("PASS_COMPLETE_ORIGINAL405_SOURCE_AND_ALL_FIXED_REFERENCES_ONLY",
        "PASS_COMPLETE_ORIGINAL776_SOURCE_AND_ALL_FIXED_REFERENCES_ONLY","source status")
    coordinator.replace("PASS_ALL_ORIGINAL_WIDE405_WITH_EXPLICIT_CONTROLS5",
        "PASS_ALL_ORIGINAL_TYPED_RELU776_WITH_EXPLICIT_CONTROLS7","finite actual status")
    files["run.py"]=coordinator.value.encode()
    files["coordinator-inverse.json"]=enc(coordinator.recipe("heptatorch.typed-relu776.whole-supervisor-coordinator-inverse.v1"))
    for name in ("read-reference-body.py.txt","qualify-body.py.txt","check_source.py","lineage.py","lineage-record.json","lineage-origin.json"):files[name]=(HERE/name).read_bytes()
    files["scope.json"]=enc(dict(original_cases=776,original_control_slots=90,original_allocation_refusals=4,
        original_failed_case_indices=[404,774,775],explicit_unary_slots=4,explicit_factory_slots=3,
        group_timeout_seconds=1200,native_sha256="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057",
        source_sha256="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2",
        original_cases_changed=False,old_refusals_counted_as_pass=False,new_Torch_sampling=False,
        actual_selected_driver_sha256="0f1e787fbe7af3b2fdd66abe1c90620dec3637d2006ae384c8104e94da811788",
        existing_half_unary_controls=10,existing_f64_sqrt_controls=1,original_selected_driver_stages=3,
        new_HIA_math=False,full_original35_qualified=False,full_pytorch_rewrite_complete=False))
    out.mkdir(parents=True)
    for name,body in files.items():
        p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);p.chmod(0o644)
    files["source-lock.json"]=enc(dict(schema="heptatorch.typed-relu776.closed-source.v1",
        files=[dict(path=k,**pin(v),mode=0o644)for k,v in sorted(files.items())]))
    (out/"source-lock.json").write_bytes(files["source-lock.json"]);(out/"source-lock.json").chmod(0o644)
    print(json.dumps(dict(status="PREPARED_TYPED_RELU776_SUCCESSOR_SOURCE_ONLY",files=len(files),
        source_lock=pin(files["source-lock.json"]),source_root=str(out)),sort_keys=True))
if __name__=="__main__":main()
