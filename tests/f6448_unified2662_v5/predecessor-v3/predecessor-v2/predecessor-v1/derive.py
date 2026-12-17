"""Complete original source inverses for the exact2662 F64_48 admission and four explicit controls."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
REFERENCE='fc5d56c2dc84ebd48b0a77c1a4f2fc72ea6b75fc7c1755b8eb38401e9605e10b'
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def apply(raw,edits):
    text=raw.decode()
    for old,new,count in edits:
        need(old!=new and text.count(old)==count and new not in text,'exact counted full-source edit: '+old[:100]);text=text.replace(old,new)
    reverse=text
    for old,new,count in reversed(edits):
        need(reverse.count(new)==count,'complete inverse edit count');reverse=reverse.replace(new,old)
    need(reverse.encode()==raw,'every original byte recovered');derived=text.encode();ast.parse(derived)
    return derived,dict(original=identity(raw),derived=identity(derived),complete_original_inverse=True,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def definitions(raw):
    return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def derive():
    pins=json.loads((HERE/'source-lock.json').read_bytes());result={};proof={}
    def base(name):
        raw=(HERE/name).read_bytes();need(identity(raw)==pins[name],'entire fixed predecessor source: '+name);return raw
    result['admission'],proof['admission']=apply(base('basis-admission.py'),[
        ('heptatorch.typed-relu776-unified2662.admission.v1','heptatorch.f6448-unified2662.admission.v1',1)])
    original=base('basis-owner.py')
    result['owner2662'],proof['owner2662']=apply(original,[('functions == 736','functions == 2662',2),
        ('need(dtype == 0 or w(node, 32) == w(node, 384) == w(node, 360) == 0, "nonfloat-gradient-role", node=i)',
         'need(dtype == 0 or w(node, 32) == w(node, 384) == w(node, 360) == 0 or EXACT_F64_LEAF_ROLE(snapshot, i), "nonfloat-gradient-role", node=i)',1)])
    old,new=definitions(original),definitions(result['owner2662']);need(old.keys()==new.keys(),'complete original Owner function population')
    need(all(old[k]==new[k] for k in old if k not in ('bind_profile','_parent_verify_snapshot')),'all original Owner methods except two count guards and exact leaf-domain predicate retained')
    original=base('basis-legacy-successors.py')
    result['legacy_successors'],proof['legacy_successors']=apply(original,[
        ("require(len(retained)==61 and [row['label'] for row in successful if row['label'] not in LABELS]==expected_labels", "require(len(retained)==57 and [row['label'] for row in successful if row['label'] not in (*LABELS,*EXACT_NEW4_LABELS)]==expected_labels",1),
        ('and len(successful)==26 and all(row[\'actual_status\']==row[\'expected_status\'] for row in driver.operations)', 'and len(successful)==30 and all(row[\'actual_status\']==row[\'expected_status\'] for row in driver.operations)',1),
        ('exact61 original refusals,24 original numeric successors and2 explicit view successors','exact57 original refusals,24 prior numeric successors,2 prior views and4 explicit current controls',1),
        ('return dict(details,actual_refusals=61,actual_successful_negations=1,','return dict(details,actual_refusals=57,actual_successful_negations=1,',1)])
    old,new=definitions(original),definitions(result['legacy_successors']);need(old.keys()==new.keys() and all(old[k]==new[k] for k in old if k!='EntryOverlay'),'all complete original view Family, numerical, Owner and lifetime methods retained')
    original=base('basis-readback.py')
    result['readback'],proof['readback']=apply(original,[
        ("SOURCE = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'","SOURCE = '"+SOURCE+"'",1),
        ("IMAGE = '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'","IMAGE = '"+IMAGE+"'",1),
        ("REFERENCE = 'b1dafeed270b4dd226c349dece9d7f6213c2dabd34681685d97ec13c068e9b11'","REFERENCE = '"+REFERENCE+"'",1),
        ("wrapper = repository / 'tests/current_runtime_f64_fixtures.py'","wrapper = Path(EXACT_ENTRY)",2),
        ("stat.S_ISREG(before.st_mode) and before.st_nlink==1","stat.S_ISREG(before.st_mode) and (before.st_nlink==1 or EXACT_SHARED_WHEEL_ALIAS(path,before))",2),
        ("and details['actual_refusals'] == 61 and details['actual_successful_views'] == 2","and details['actual_refusals'] == 57 and details['actual_successful_views'] == 2\n                        and details['actual_successful_aliases'] == 2 and details['actual_successful_sqrt'] == 1\n                        and details['native_AD_structure_controls'] == 1 and details['AD_factory_Torch_compatibility_claimed'] is False",1),
        ('all original87 requests,61 retained refusals,two checked views,one checked negation and23 checked arithmetic results','all original87 requests,57 refusals,25 numerical successors,2 views,2 aliases and1 native-only leaf control',1),
        ('unchanged_other_refusal_expectations=59, retained_refusals=61,','unchanged_other_refusal_expectations=55, retained_refusals=57,',1),
        ('actual_numeric_successors=24, actual_view_successors=2, public_f64_view_successor=view_proof,','actual_numeric_successors=25, actual_view_successors=2, actual_alias_successors=2, native_AD_structure_controls=1,\n        AD_factory_Torch_compatibility_claimed=False, public_f64_view_successor=view_proof,',1)])
    old,new=definitions(original),definitions(result['readback']);need(old.keys()==new.keys(),'complete original physical reader definition population')
    changed={'Bound','Inputs','admission','outer_execution','qualify_f64_48'}
    need(all(old[k]==new[k] for k in old if k not in changed),'whole original RecordedCase SavedIO Driver resource/prlimit/frame/Owner replay predicates unchanged')
    proof.update(schema='heptatorch.f6448.unified2662.complete-source-inverse.v1',original_numeric_groups=33,original_boundary_cases=12,original_entry_requests=87,original_allocation_controls=2,
        original_numeric_values=1798174,current_refusals=57,current_numeric_successors=25,current_view_successors=2,current_alias_successors=2,native_AD_structure_controls=1,
        AD_factory_Torch_compatibility_claimed=False,original_source_and_evidence_modified=False,old_image_PASS_transferred=False,full_project_status='HOLD')
    return result,proof
