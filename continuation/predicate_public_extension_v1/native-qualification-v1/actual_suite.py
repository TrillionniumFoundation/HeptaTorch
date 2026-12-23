"""Finite public predicate observations using complete original predicate readers.

Only the actual native HIA and the fixed actual Torch determine classification.
Original literal recipes, raw bits, Torch factories and metadata observers remain
source-bound. This module neither installs a Runtime nor qualifies a profile.
"""
import ast
import copy
import hashlib
import math
from pathlib import Path
import struct
import traceback
import types

SCHEMA = "heptatorch.public-predicate-extension.finite-suite.v1"
STATUS = "PASS_COMPLETE_ACTUAL_PUBLIC_PREDICATE158"
NO_RESULT_EDGES = (32,40,48,56,72,80,88,176,184,248,280,288,296,312,360,384,392,400,408,
                   584,592,600,608,616,624,640,648,656,664)


def need(condition, message):
    if not condition:
        raise ValueError("actual public isfinite: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


def module_from_complete(read, pin, label):
    raw = read(pin)
    need(identity(raw) == {key:pin[key] for key in ("bytes","sha256","blob_sha")},
         "whole original input " + pin["path"])
    module = types.ModuleType(label)
    module.__file__ = pin["path"]
    exec(compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(pin) == raw, "whole original module retained")
    return module, raw


def region(raw, node):
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def operation_pair(plan):
    pairs = (("isnan",120),("isinf",121),("isposinf",123),("isneginf",124),("signbit",126))
    operation,opcode = plan["operation"],plan["opcode"]
    need(type(operation) is str and type(opcode) is int
         and (operation,opcode) in pairs, "one exact separately qualified native predicate")
    return operation,opcode


def validate_operation(report, plan, originals=None):
    operation,opcode = operation_pair(plan)
    need(report["predicate_operation"] == operation and report["predicate_opcode"] == opcode
         and report["original_operation_in_CASES"] is (operation != "signbit")
         and report["original_public_input_ordinals"] == plan["original_public_input_ordinals"],
         "actual suite keeps exact operation and original input-recipe provenance")
    expected = [(form,index,input_ordinal) for form in plan["call_forms"]
                for index,input_ordinal in zip(plan["original_case_indices"],
                                              plan["original_public_input_ordinals"])]
    need(len(report["paired"]) == len(expected) == 158, "complete bound predicate population")
    for row,(form,index,input_ordinal) in zip(report["paired"],expected):
        need(row["call_form"] == form and row["original_case_index"] == index
             and row["original_input_ordinal"] == input_ordinal
             and row["spec"]["operation"] == operation and row["spec"]["opcode"] == opcode,
             "each public call keeps the selected native operation and original recipe identity")
    if originals is not None:
        need(originals["operation"] == operation and originals["opcode"] == opcode
             and originals["selected_input_ordinals"] == plan["original_public_input_ordinals"],
             "same whole-source original recipe selection")


def load_originals(read, plan):
    cases, cases_raw = module_from_complete(read, plan["original_cases"], "isfinite_exact_original_cases")
    need(len(cases.INPUTS) == plan["original_total_inputs"] == 97
         and len(cases.CASES) == plan["original_total_cases"] == 485
         and cases.CASE_SHA256 == hashlib.sha256(cases.canonical(cases.CASES)).hexdigest(),
         "complete unchanged97 input and485 original operation recipe populations")
    operation,opcode = operation_pair(plan)
    public_inputs = [(index,row) for index,row in enumerate(cases.INPUTS)
                     if row["native_dtype"] in (0,1,2,4,5,6)]
    if operation == "signbit":
        need(operation not in cases.OPERATIONS,
             "signbit is a new operation on unchanged recipes, never an original CASES ordinal")
        selected = [(None,dict(row,operation=operation,opcode=opcode)) for index,row in public_inputs]
    else:
        need(cases.OPERATIONS[operation] == opcode, "exact existing native predicate opcode")
        selected = [(index,row) for index,row in enumerate(cases.CASES)
                    if row["operation"] == operation and row["native_dtype"] in (0,1,2,4,5,6)]
    need(len(selected) == len(public_inputs) == 79
         and plan["public_dtype_codes"] == [0,1,2,4,5,6]
         and [index for index,row in public_inputs] == plan["original_public_input_ordinals"]
         and plan["original_public_input_ordinals"] == list(range(79))
         and [index for index,row in selected] == plan["original_case_indices"]
         and [row["name"] for index,row in selected] ==
             [row["name"] for index,row in public_inputs] == plan["exact_original_names"]
         and plan["operation_exists_in_original_CASES"] is (operation != "signbit")
         and all(row["opcode"] == opcode and row["operation"] == operation for index,row in selected)
         and all(row == dict(original,operation=operation,opcode=opcode)
                 for (index,row),(input_index,original) in zip(selected,public_inputs))
         and plan["call_forms"] == ["tensor","functional"]
         and plan["paired_case_count"] == 158
         and plan["native_empty_Owner_checks_per_child"] == 159,
         "all79 whole original input recipes and both forms of one explicitly bound native operation")
    source_rows = {}
    trees = {}
    for role in ("original_native_observer","original_reference","original_Memory"):
        pin = plan[role]
        raw = read(pin)
        need(identity(raw) == {key:pin[key] for key in ("bytes","sha256","blob_sha")},
             "whole original observation provider")
        compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
        trees[role] = ast.parse(raw, filename=pin["path"])
        source_rows[role] = raw

    def function(tree, name, cls=None):
        body = tree.body
        if cls is not None:
            candidates = [node for node in body if isinstance(node,ast.ClassDef) and node.name == cls]
            need(len(candidates) == 1, "one complete original observer class")
            body = candidates[0].body
        candidates = [node for node in body if isinstance(node,ast.FunctionDef) and node.name == name]
        need(len(candidates) == 1, "one complete original observation function")
        return copy.deepcopy(candidates[0])

    native_tree, memory_tree = trees["original_native_observer"], trees["original_Memory"]
    require_node = function(native_tree, "require")
    memory_nodes = [copy.deepcopy(node) for node in memory_tree.body
                    if isinstance(node,ast.ClassDef) and node.name == "Memory"]
    assignments = [copy.deepcopy(node) for node in memory_tree.body if isinstance(node,ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0],ast.Name)
                   and node.targets[0].id in ("BASE","MASK")]
    need(len(memory_nodes) == 1 and len(assignments) == 2, "whole original Memory with its two fixed constants")
    native_namespace = dict(struct=struct, math=math, WIDTHS=cases.WIDTHS, DTYPES=cases.DTYPES)
    native_nodes = [require_node, *assignments, memory_nodes[0]]
    tensor_node = function(native_tree, "tensor", "Observer")
    check_node = function(memory_tree, "check", "Observer")
    observer_class = ast.ClassDef(name="ExactOriginalPredicateObserver", bases=[], keywords=[],
        body=[check_node,tensor_node], decorator_list=[], type_params=[])
    native_nodes.append(observer_class)
    exec(compile(ast.fix_missing_locations(ast.Module(body=native_nodes,type_ignores=[])),
                 "whole-original-predicate-observation-regions", "exec", dont_inherit=True, optimize=0),
         native_namespace)

    reference_tree = trees["original_reference"]
    reference_nodes = [function(reference_tree,name) for name in ("setup","tensor")]
    reference_namespace = dict(struct=struct,raw_input=cases.raw_input,
                               sha=lambda raw:hashlib.sha256(raw).hexdigest())
    exec(compile(ast.fix_missing_locations(ast.Module(body=reference_nodes,type_ignores=[])),
                 "whole-original-fixed-Torch-observation-regions", "exec", dont_inherit=True, optimize=0),
         reference_namespace)
    protected = [
        dict(role="original_native_observer", name="Observer.tensor",
             **identity(region(source_rows["original_native_observer"],tensor_node))),
        dict(role="original_native_observer", name="require",
             **identity(region(source_rows["original_native_observer"],require_node))),
        dict(role="original_Memory", name="Memory", **identity(region(source_rows["original_Memory"],memory_nodes[0]))),
        dict(role="original_Memory", name="Observer.check", **identity(region(source_rows["original_Memory"],check_node))),
    ]
    protected += [dict(role="original_reference", name=node.name,
                       **identity(region(source_rows["original_reference"],node))) for node in reference_nodes]
    return dict(cases=cases, selected=selected, native=native_namespace, reference=reference_namespace,
                complete_original_regions=protected, original_case_sha256=cases.CASE_SHA256,
                operation=operation,opcode=opcode,
                selected_input_ordinals=[index for index,row in public_inputs])


def write_blob(base, folder, raw, recorded):
    need(type(raw) is bytes, "complete actual observed bytes")
    digest = base.identity(raw)
    path = folder / "blobs" / (digest["sha256"] + ".bin")
    if path.exists():
        saved, fact = base.whole(path, digest)
        need(saved == raw and recorded[str(path)] == fact, "complete repeated actual byte observation")
    else:
        fact = base.write_bytes(path, raw)
        recorded[str(path)] = fact
    return dict(path="blobs/" + path.name, **digest)


def native_api_class(original_adapter, originals):
    class NativeAPI(original_adapter.NativeAPI):
        backend = "native"

        def __init__(self, base, output, runtime, observer, package):
            super().__init__(base, output, runtime, observer)
            self.package = package
            (self.output / "blobs").mkdir()
            self.blob_facts = {}
            self.last_observation_checkpoint = None
            self.observation_label = None
            actual = originals["native"]["ExactOriginalPredicateObserver"]()
            actual.checks = 0
            actual.wire = runtime._wire
            actual.one = self.original_query
            actual.s = self
            self.exact_observer = actual

        def original_query(self, *command):
            record, = self.runtime._exchange_locked([command])
            self.base.need(record["opcode"] == command[0], "one original actual observation response")
            return record

        def owner(self):
            raw, row = self._capture_locked(self.observation_label)
            self.last_observation_checkpoint = row
            return dict(bytes=raw, **{key:row["owner"][key] for key in ("pointer","length","live")})

        def setup(self, spec):
            raw = originals["cases"].raw_input(spec)
            created = []
            try:
                with self.runtime._lock:
                    self.runtime._check_open()
                    self.runtime._drain_locked()
                    shape = spec["shape"] if spec["strides"] is None else [spec["input_count"]]
                    backing = self.runtime._from_bytes_locked(raw,shape,spec["native_dtype"],spec["requires_grad"])
                    created.append(backing)
                if spec["strides"] is None:
                    return backing, created
                source = backing.as_strided(spec["shape"],spec["strides"],spec["offset"])
                created.insert(0,source)
                return source, created
            except BaseException as primary:
                for value in created:
                    try:
                        value.close()
                    except BaseException as cleanup:
                        primary.add_note("input factory cleanup also failed: " + repr(cleanup))
                raise

        def observe(self, value, label):
            with self.runtime._lock:
                self.runtime._check_open()
                self.runtime._drain_locked()
                self.runtime._require_tensor(value)
                self.observation_label = label
                metadata, descriptor = self.exact_observer.tensor(value._handle)
                checkpoint = self.last_observation_checkpoint
                need(checkpoint is not None and checkpoint["label"] == label,
                     "original observer used the complete actual Owner capture")
            encoded = {key:write_blob(self.base,self.output,item,self.blob_facts)
                       if key in ("logical","storage") else item for key,item in metadata.items()}
            return encoded, dict(complete_descriptor_words=list(descriptor),checkpoint=checkpoint,
                                 handle=value._handle,storage=descriptor[27],version_handle=descriptor[28])

        def predicate(self, source, form):
            operation = originals["operation"]
            return getattr(source,operation)() if form == "tensor" else getattr(self.package,operation)(source)

        def rng(self):
            return self.runtime.get_rng_state_bytes()

        def release_inputs(self, values):
            for value in values:
                value.close()

        def release_result(self, value):
            value.close()

        def empty(self, label):
            return self.assert_empty(label)

        def assert_native_result(self, before, after, result):
            self.base.need(before["complete_descriptor_words"] == after["complete_descriptor_words"],
                           "all84 complete original input descriptor words unchanged")
            a,b = before,result
            self.base.need(a["handle"] != b["handle"] and a["storage"] != b["storage"]
                           and a["version_handle"] != b["version_handle"],
                           "fresh actual Tensor Storage and Version handles")
            words = result["complete_descriptor_words"]
            self.base.need([words[offset//8] for offset in NO_RESULT_EDGES] == [0]*len(NO_RESULT_EDGES),
                           "all original no-gradient Saved-view and input-ownership edges remain absent")

        def finish_observations(self):
            for path,fact in self.blob_facts.items():
                self.base.need(self.base.whole(path,fact["identity"])[1] == fact,
                               "all complete native observed logical and Storage files unchanged")
            return list(self.blob_facts.values())

    return NativeAPI


class TorchAPI:
    backend = "torch"

    def __init__(self, base, output, torch, originals, progress):
        self.base, self.output, self.torch = base,Path(output),torch
        self.originals, self.progress = originals,progress
        self.output.mkdir(parents=True,exist_ok=False)
        (self.output / "blobs").mkdir()
        self.blob_facts = {}

    def setup(self, spec):
        return self.originals["reference"]["setup"](self.torch,spec)

    def observe(self, value, label):
        observed = self.originals["reference"]["tensor"](self.torch,value,self.output)
        for field in ("logical","storage"):
            row = observed[field]
            path = self.output / row["path"]
            raw,fact = self.base.whole(path,row)
            need(self.base.identity(raw) == {key:row[key] for key in ("bytes","sha256")},
                 "whole original actual Torch byte observation")
            if str(path) in self.blob_facts:
                need(self.blob_facts[str(path)] == fact, "unchanged original Torch repeated Storage/logical file")
            else:
                self.blob_facts[str(path)] = fact
        return observed, dict(tensor_identity=value._cdata,storage_identity=value.untyped_storage()._cdata)

    def predicate(self, source, form):
        operation = self.originals["operation"]
        return getattr(source,operation)() if form == "tensor" else getattr(self.torch,operation)(source)

    def rng(self):
        return bytes(self.torch.get_rng_state().tolist())

    def release_inputs(self, values):
        return None

    def release_result(self, value):
        return None

    def save_progress(self, report):
        return self.progress(report)

    def empty(self, label):
        return None

    def assert_native_result(self, before, after, result):
        need(before["tensor_identity"] == after["tensor_identity"]
             and before["storage_identity"] == after["storage_identity"]
             and before["tensor_identity"] != result["tensor_identity"]
             and before["storage_identity"] != result["storage_identity"],
             "unchanged actual Torch input and fresh result Tensor/Storage")

    def finish_observations(self):
        for path,fact in self.blob_facts.items():
            need(self.base.whole(path,fact["identity"])[1] == fact,
                 "all complete actual Torch observations remain unchanged")
        return list(self.blob_facts.values())


def validate_suite(report, plan, native):
    need(report["schema"] == SCHEMA and report["status"] == STATUS
         and report["original_case_sha256"]
         and report["public_call_forms"] == ["tensor","functional"]
         and report["case_count"] == len(report["paired"]) == 158
         and report["original_public_recipe_count"] == 79
         and report["failures"] == [] and report["active_case"] is None
         and report["classification_in_Python"] is False
         and report["full_PyTorch_qualification"] is False,
         "complete actual finite suite only")
    need([row["name"] for row in report["paired"]] == plan["expected_case_names"]
         and [row["ordinal"] for row in report["paired"]] == list(range(158)),
         "all actual original recipes in exact call-form order")
    for row in report["paired"]:
        need(row["accepted"] is True and row["input_unchanged"] is True
             and row["rng_unchanged"] is True and row["fresh_tensor_and_storage"] is True
             and row["result_survives_input_release"] is True
             and row["output"] == row["output_after_input_release"]
             and row["output"]["dtype"] == "torch.bool"
             and row["output"]["requires_grad"] is False
             and row["output"]["history_present"] is False
             and row["output"]["is_leaf"] is True and row["output"]["is_view"] is False
             and row["output"]["retains_grad"] is False
             and row["output"]["version"] == 0,
             "all complete actual result/lifetime/metadata predicates")
    need(len(report["complete_empty_Owner_checks"]) == (159 if native else 0),
         "explicit finite native empty-Owner scope, no synthetic reference Owner")
    if native:
        need(len(report["complete_native_case_observations"]) == 158
             and all(row["status"] == "PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
                     for row in report["complete_empty_Owner_checks"]),
             "every original physical empty Owner and all actual native descriptor observations")
    else:
        need(report["complete_native_case_observations"] == [],
             "reference contains no simulated native observation")


def run_suite(api, plan, originals):
    report = dict(schema=SCHEMA,status="RUNNING",original_case_sha256=originals["original_case_sha256"],
        original_recipe_source=plan["original_cases"],original_public_recipe_count=79,
        predicate_operation=plan["operation"],predicate_opcode=plan["opcode"],
        original_operation_in_CASES=plan["operation_exists_in_original_CASES"],
        original_public_input_ordinals=list(plan["original_public_input_ordinals"]),
        public_call_forms=["tensor","functional"],paired=[],case_count=0,active_case=None,failures=[],
        complete_original_observation_regions=originals["complete_original_regions"],
        complete_native_case_observations=[],complete_empty_Owner_checks=[],
        classification_in_Python=False,source_predictions_used_as_oracle=False,
        original485_qualification_transferred=False,full_PyTorch_qualification=False)
    if api.backend == "native":
        report["complete_empty_Owner_checks"].append(api.empty(plan["operation"]+"-before-all-cases"))
    api.save_progress(report)
    ordinal = 0
    for form in plan["call_forms"]:
        for original_index,spec in originals["selected"]:
            label = form + ":" + spec["name"]
            source = inputs = result = None
            primary = None
            report["active_case"] = dict(ordinal=ordinal,name=label,original_case_index=original_index,phase="START")
            api.save_progress(report)
            try:
                rng = api.rng()
                source,inputs = api.setup(spec)
                before,before_private = api.observe(source,label+":input-before")
                report["active_case"]["phase"] = "INPUT_OBSERVED"
                api.save_progress(report)
                result = api.predicate(source,form)
                output,result_private = api.observe(result,label+":result")
                after,after_private = api.observe(source,label+":input-after")
                need(after == before, "complete original input metadata and bytes unchanged")
                api.assert_native_result(before_private,after_private,result_private)
                need(output["dtype"] == "torch.bool" and output["element_size"] == 1
                     and output["shape"] == before["shape"] and output["numel"] == before["numel"]
                     and output["storage_offset"] == 0 and output["storage_bytes"] == output["numel"]
                     and output["requires_grad"] is False and output["history_present"] is False
                     and output["is_leaf"] is True and output["is_view"] is False
                     and output["retains_grad"] is False and output["version"] == 0,
                     "actual native/Torch Bool result metadata with no autograd history")
                api.release_inputs(inputs)
                source = inputs = None
                survives,survives_private = api.observe(result,label+":after-input-release")
                need(survives == output, "entire result survives release of every input owner")
                api.release_result(result)
                result = None
                need(api.rng() == rng, "complete actual RNG state unchanged")
                row = dict(ordinal=ordinal,name=label,original_case_index=original_index,call_form=form,
                    original_input_ordinal=originals["selected_input_ordinals"][ordinal % 79],
                    spec=copy.deepcopy(spec),input=before,output=output,output_after_input_release=survives,
                    accepted=True,input_unchanged=True,rng_unchanged=True,fresh_tensor_and_storage=True,
                    result_survives_input_release=True)
                report["paired"].append(row)
                if api.backend == "native":
                    report["complete_native_case_observations"].append(dict(ordinal=ordinal,name=label,
                        input_before=before_private,result=result_private,input_after=after_private,
                        result_after_input_release=survives_private))
                    report["complete_empty_Owner_checks"].append(api.empty(label+":all-inputs-and-result-released"))
                report["case_count"] = len(report["paired"])
                report["active_case"] = None
                api.save_progress(report)
            except BaseException as error:
                primary = error
                report["status"] = "FAIL_ACTUAL_PUBLIC_ISFINITE"
                report["failures"].append(dict(ordinal=ordinal,name=label,complete_error=error_record(error)))
                raise
            finally:
                cleanup = []
                if inputs is not None:
                    try:
                        api.release_inputs(inputs)
                    except BaseException as error:
                        cleanup.append(error)
                if result is not None:
                    try:
                        api.release_result(result)
                    except BaseException as error:
                        cleanup.append(error)
                for error in cleanup:
                    report["failures"].append(dict(ordinal=ordinal,name=label,cleanup_error=error_record(error)))
                    if primary is not None:
                        primary.add_note("actual case cleanup also failed: " + repr(error))
                if primary is not None or cleanup:
                    report["status"] = "FAIL_ACTUAL_PUBLIC_ISFINITE"
                    try:
                        api.save_progress(report)
                    except BaseException as retained:
                        if primary is not None:
                            primary.add_note("complete partial suite retention also failed: " + repr(retained))
                        elif cleanup:
                            cleanup[0].add_note("complete partial suite retention also failed: " + repr(retained))
                    if primary is None and cleanup:
                        raise cleanup[0]
            ordinal += 1
    report["status"] = STATUS
    report["complete_observed_blob_files"] = api.finish_observations()
    validate_operation(report,plan,originals)
    validate_suite(report,plan,api.backend == "native")
    api.save_progress(report)
    return report


def read_observation(base, root, value):
    result = {}
    for key,item in value.items():
        if key in ("logical","storage"):
            need(set(item) == {"path","bytes","sha256"}
                 and type(item["sha256"]) is str and len(item["sha256"]) == 64
                 and all(char in "0123456789abcdef" for char in item["sha256"])
                 and type(item["bytes"]) is int and 0 <= item["bytes"] <= 1<<20
                 and item["path"] == "blobs/"+item["sha256"]+".bin",
                 "exact whole original observed-byte role")
            path = Path(root) / item["path"]
            raw,fact = base.whole(path,item)
            need(base.identity(raw) == {name:item[name] for name in ("bytes","sha256")},
                 "complete physical observed-byte identity")
            result[key] = raw
        else:
            result[key] = item
    return result


def compare_operation(base, native, reference, native_root, reference_root, plan, *, cold=False):
    """Bind the operation, then execute the entire original strict byte comparator."""
    validate_operation(native,plan)
    validate_operation(reference,plan)
    report = compare_complete(base,native,reference,native_root,reference_root,plan,cold=cold)
    report["predicate_operation"],report["predicate_opcode"] = operation_pair(plan)
    report["original_strict_comparator_unchanged"] = True
    report["legacy_isfinite_comparison_schema_retained"] = True
    return report


def compare_complete(base, native, reference, native_root, reference_root, plan, *, cold=False):
    validate_suite(native,plan,True)
    validate_suite(reference,plan,cold)
    result = dict(schema="heptatorch.public-isfinite.complete-comparison.v1",
        status="RUNNING",complete_comparisons=[],comparison_count=158,
        original_recipe_source=plan["original_cases"],original_public_recipe_count=79,
        comparison_kind="native-cold-consistency" if cold else "native-fixed-Torch",
        tolerance_used=False,classification_in_Python=False,source_predictions_used_as_oracle=False,
        original485_qualification_transferred=False,full_domain_qualification=False)
    for ordinal,(left,right) in enumerate(zip(native["paired"],reference["paired"])):
        need(left["ordinal"] == right["ordinal"] == ordinal
             and left["name"] == right["name"] == plan["expected_case_names"][ordinal],
             "exact paired original recipe/call-form identity")
        metadata_equal = base.encode(left) == base.encode(right)
        raw_equal = all(read_observation(base,native_root,left[field]) ==
                        read_observation(base,reference_root,right[field])
                        for field in ("input","output","output_after_input_release"))
        result["complete_comparisons"].append(dict(ordinal=ordinal,name=left["name"],
            equal=metadata_equal and raw_equal,complete_metadata_equal=metadata_equal,
            complete_raw_observed_bytes_equal=raw_equal,
            complete_native=left,complete_reference=right))
    need(len(result["complete_comparisons"]) == 158, "all complete158 comparisons retained")
    result["status"] = ("PASS_ALL158_COMPLETE_STRICT_PUBLIC_ISFINITE_COMPARISONS"
                        if all(row["equal"] for row in result["complete_comparisons"])
                        else "FAIL_COMPLETE_STRICT_PUBLIC_ISFINITE_COMPARISONS")
    return result
