"""Explicit existing image, unchanged Oracle, and complete physical source mapping."""
import fcntl,hashlib,importlib.util,json,os,stat,sys,types
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE="c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
OWN=("context.py","derive.py","core.py","run.py","check.py","input-lock.json","README.md")
FIELDS=("binary","build_report","previous_build_report","parent_source","parent_build_report",
        "seed_parent_source","seed_parent_build_report","ancestor_source","ancestor_build_report",
        "base_build_report","common_build_report","donor_parent_source","layout_build_report")

def need(value,message):
    if not value:raise ValueError(message)

def identity(path):
    h=hashlib.sha256();count=0
    with Path(path).open("rb") as stream:
        for raw in iter(lambda:stream.read(1<<20),b""):h.update(raw);count+=len(raw)
    return dict(bytes=count,sha256=h.hexdigest())

def load(path,name):
    before=identity(path)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    need(identity(path)==before,"entire actual imported producer unchanged")
    return value

def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")

class Context:
    def __init__(self,args):
        self.args=args
        self.current_root=ROOT
        self.output=args.output.absolute()
        self.oracle_python=args.oracle_python.absolute()
        self.wheel=args.wheel.absolute()
        self.pip_report=args.pip_report.absolute()
        self.binding=load(ROOT/"tests/common2778_f64_seed_boundaries_v1/binding.py",
                          "existing2778_complete_direct10_binding")
        shared=self.binding.configure(args,self.binding)
        self.baseline_root=shared.baseline_root
        self.candidate_root=shared.candidate_root
        self.baseline_execution=Path(args.previous_build_report).resolve(strict=True).parents[2]
        self.candidate_binary=Path(args.binary).resolve(strict=True)
        self.candidate_build=Path(args.build_report).resolve(strict=True).parents[1]
        self.clone_entry=ROOT/"tests/common2778_f64_clone_v1/single.py"
        self._capture=None
        self._source_modes=None
        self._core=None
        self.derivation=load(HERE/"derive.py","existing2778_complete_coordinator_inverses")
        self.lock=json.loads((HERE/"input-lock.json").read_bytes())
        need(self.lock["schema"]=="heptatorch.common2778.existing-complete-populations.inputs.v1"
             and self.lock["source_sha256"]==SOURCE and self.lock["new_cold_builds"]==0
             and self.lock["explicit_existing_builds"]==[2671,2678,2699,2711,2712,2713,2764,2778],
             "explicit complete restored-eight-build profile, never fresh23")
        self.original_phase_path=self.baseline_root/"tools/ci/common2764_clone_coexistence_v1/run.py"
        self.original_core_path=self.baseline_root/"tools/ci/common2764_f64_boundaries_v1/run.py"
        self.original_f32_path=self.baseline_root/"tools/ci/common2711_clone_overlap_fresh_v1/run.py"
        for relative,pin in self.lock["prototype_files"].items():
            need(identity(ROOT/relative)==pin,"entire frozen local prototype "+relative)
        for relative,pin in self.lock["current_gate_sources"].items():
            need(identity(ROOT/relative)==pin,"entire current gate dependency "+relative)
        for original,prototype in ((self.original_phase_path,self.derivation.PHASE),
                                    (self.original_core_path,self.derivation.CORE),
                                    (self.original_f32_path,self.derivation.F32)):
            need(original.read_bytes()==prototype.read_bytes(),"complete original physical coordinator equals fixed prototype")
        self.original_phase=load(self.original_phase_path,"existing2778_unchanged_whole_original_phase")
        self.original_core=load(self.original_core_path,"existing2778_unchanged_whole_original_core")
        source,self.f32_derivation=self.derivation.derive_f32(self.original_f32_path.read_bytes())
        self.f32=types.ModuleType("existing2778_entire_original_F32_coordinator")
        self.f32.__file__=str(self.original_f32_path)
        self.f32.__dict__["_EXISTING_BASELINE_EXECUTION"]=self.baseline_execution
        exec(compile(source,str(self.original_f32_path)+":existing-observation","exec",
                     dont_inherit=True,optimize=0),self.f32.__dict__)
        self.resources=self.f32.resource_module(self.f32.fixed_inputs()[0])
        self.profile=self.f32.resource_limits()
        self.global_oracle_lock=self.candidate_root/"build/strict-oracle.lock"
        self._check_arguments()

    def _check_arguments(self):
        E=self.baseline_execution
        expected=dict(binary=self.candidate_build/"native/heptatorch",
            build_report=self.candidate_build/"native/build.json",
            previous_build_report=E/"common2764-build/native/build.json",
            parent_source=E/"common2712-build/aggregate.hepta",
            parent_build_report=E/"common2712-build/native/build.json",
            seed_parent_source=E/"common2711-build/aggregate.hepta",
            seed_parent_build_report=E/"common2711-build/native/build.json",
            ancestor_source=E/"common2699-build/aggregate.hepta",
            ancestor_build_report=E/"common2699-build/native/build.json",
            base_build_report=E/"common2678-build/native/build.json",
            common_build_report=E/"common2671-build/native/build.json",
            donor_parent_source=E/"donor2553/aggregate.hepta",
            layout_build_report=E/"common2713-build/native/build.json")
        for name,value in expected.items():
            need(Path(getattr(self.args,name)).resolve(strict=True)==value.resolve(strict=True),
                 "actual unchanged physical input path "+name)
        need(self.binding.SOURCE==SOURCE and self.binding.execution()["functions"]==2778,
             "actual complete current execution lock")
        need(self.oracle_python.is_file() and self.wheel.is_file() and self.pip_report.is_file(),
             "explicit actually installed interpreter, whole wheel and real original pip report")
        need(not self.output.exists() and self.output==self.output.resolve()
             and not any(self.output.is_relative_to(p) for p in
                 (self.baseline_root,self.candidate_root,self.current_root,self.baseline_execution,self.candidate_build)),
             "fresh output distinct from every immutable physical input root")

    def install_core(self):
        if self._core is not None:return self._core
        value=types.ModuleType("existing2778_complete_direct10_core")
        value.__file__=str(HERE/"core.py");value.__dict__["_CONTEXT"]=self
        raw=(HERE/"core.py").read_bytes()
        exec(compile(raw,str(HERE/"core.py"),"exec",dont_inherit=True,optimize=0),value.__dict__)
        need((HERE/"core.py").read_bytes()==raw,"complete new coordinator source unchanged")
        self._core=value
        return value

    def fixed_phase_inputs(self):
        old_lock,old_core_lock,old_rows,unused=self.original_phase.fixed_inputs()
        paths={self.baseline_root/name for name in old_rows}
        paths.update(self.binding.source_paths())
        for relative,pin in self.lock["prototype_files"].items():
            need(identity(ROOT/relative)==pin,"complete prototype input unchanged "+relative)
            paths.add(ROOT/relative)
        for relative,pin in self.lock["current_gate_sources"].items():
            need(identity(ROOT/relative)==pin,"complete current gate dependency unchanged "+relative)
            paths.add(ROOT/relative)
        clone_lock=json.loads((ROOT/"tests/common2778_f64_clone_v1/source-lock.json").read_bytes())
        for group in ("complete_original_sources","complete_shared_binding_sources"):
            for relative,pin in clone_lock[group].items():
                need(identity(ROOT/relative)==pin,"entire actual original clone producer "+relative)
                paths.add(ROOT/relative)
        for name in ("adapter.py","single.py","chain.py","source-lock.json"):
            paths.add(ROOT/"tests/common2778_f64_clone_v1"/name)
        for name in OWN:paths.add(HERE/name)
        for path in paths:
            need(path.is_file() and not path.is_symlink() and path.absolute()==path.resolve(strict=True),
                 "declared complete physical producer has no symlink or root alias")
        paths={p.resolve(strict=True) for p in paths}
        mapping={}
        for path in sorted(paths):
            need(path.is_file() and not path.is_symlink(),"one complete regular physical producer")
            if path.is_relative_to(self.current_root):name="current/"+path.relative_to(self.current_root).as_posix()
            elif path.is_relative_to(self.baseline_root):name="baseline/"+path.relative_to(self.baseline_root).as_posix()
            elif path.is_relative_to(self.candidate_root):name="candidate/"+path.relative_to(self.candidate_root).as_posix()
            else:raise ValueError("unlisted complete physical producer root "+str(path))
            need(name not in mapping,"one physical source per capture name")
            mapping[name]=path
        need(len(mapping)==len(paths)==len(set(mapping.values())),"all physical sources captured one-to-one")
        rows={name:identity(path) for name,path in mapping.items()}
        modes={name:stat.S_IMODE(path.stat().st_mode) for name,path in mapping.items()}
        if self._capture is not None:
            need(mapping==self._capture and modes==self._source_modes,"entire physical path and mode census unchanged")
        self._capture=mapping;self._source_modes=modes
        lock=dict(existing_profile=self.lock,complete_original_phase_lock=old_lock,
                  complete_original_core_lock=old_core_lock,complete_original_clone_lock=clone_lock)
        return lock,old_core_lock,rows,self.install_core()

    def source_path(self,name):
        need(self._capture is not None and name in self._capture,"whole declared physical source")
        return self._capture[name]

    def complete_binding(self,execution):
        need(Path(execution)==self.output,"current gate output bound to explicit existing-input context")
        result=self.binding.bind(self.args)
        need(result["source_sha256"]==SOURCE and result["functions"]==2778
             and result["total_actual_cold_builds"]==8 and result["all_physical_inputs_unchanged"] is True,
             "entire actual current and seven original complete cold proofs")
        return result

    def bind_original_f32(self):
        return self.f32.bind_build(self.baseline_execution)

    def phase_dependency(self,path,name):
        if path==self.original_core_path:return self.install_core()
        if path==self.original_f32_path:return self.f32
        if path==self.baseline_root/"tests/common2764_f64_seed_boundaries_v1/binding.py":return self.binding
        return load(path,name)

    def phase(self):
        source,proof=self.derivation.derive_phase(self.original_phase_path.read_bytes())
        value=types.ModuleType("existing2778_complete_original_phase14")
        value.__file__=str(self.original_phase_path);value.__dict__["_CONTEXT"]=self
        exec(compile(source,str(self.original_phase_path)+":existing-eight-cold","exec",
                     dont_inherit=True,optimize=0),value.__dict__)
        return value,proof

    def build_arguments(self):
        return [text for name in FIELDS for text in
                ("--"+name.replace("_","-"),str(Path(getattr(self.args,name)).absolute()))]

    def clone_arguments(self,reference):
        return self.build_arguments()+["--reference",str(reference)]

    def remap_f32_stage(self,row,execution):
        F=Path(execution);E=self.baseline_execution
        need(F==self.output and row["name"] in self.original_phase.F32_STAGES,"one whole original F32 phase")
        mappings={
          "--binary":(F/"common2711-build/native/heptatorch",E/"common2711-build/native/heptatorch"),
          "--build-report":(F/"common2711-build/native/build.json",E/"common2711-build/native/build.json"),
          "--parent-source":(F/"common2699-build/aggregate.hepta",E/"common2699-build/aggregate.hepta"),
          "--parent-build-report":(F/"common2699-build/native/build.json",E/"common2699-build/native/build.json"),
          "--donor-parent-source":(F/"donor2553/aggregate.hepta",E/"donor2553/aggregate.hepta"),
          "--typed-build-report":(F/"common2678-build/native/build.json",E/"common2678-build/native/build.json"),
          "--common-build-report":(F/"common2671-build/native/build.json",E/"common2671-build/native/build.json"),
          "--python":(F/"fresh-oracle/bin/python",self.oracle_python),
          "--wheel":(F/"torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl",self.wheel),
          "--pip-install":(F/"fresh-oracle-pip-report.json",self.pip_report),
        }
        original=list(row["argv"]);current=list(original);changes=[]
        for flag,(before,after) in mappings.items():
            if flag not in current:continue
            need(current.count(flag)==1,"one original explicit argument "+flag)
            index=current.index(flag)+1
            need(current[index]==str(before),"whole original planner argument before relocation "+flag)
            current[index]=str(after);changes.append(dict(index=index,flag=flag,before=str(before),after=str(after)))
        count={"capture-fresh-reference8":1,"capture-fresh-reference300":3,
               "probe8-native":7,"probe8-pure":7,"full300-native":7,"full300-pure":7}[row["name"]]
        need(len(changes)==count,"all and only actual source/build/Oracle input relocations")
        inverse=list(current)
        for item in reversed(changes):
            need(inverse[item["index"]]==item["after"],"exact actual argument inverse")
            inverse[item["index"]]=item["before"]
        need(inverse==original,"entire original F32 argv recovered")
        row=dict(row,argv=current,existing_physical_input_relocation=dict(
            original_argv=original,changes=changes,complete_original_argv_inverse=True,
            original_numeric_Owner_reference_and_pure_arguments_not_removed=True))
        return row

    def oracle_inputs(self):
        return dict(interpreter=dict(path=str(self.oracle_python),identity=identity(self.oracle_python)),
                    whole_wheel=dict(path=str(self.wheel),identity=identity(self.wheel)),
                    original_pip_report=dict(path=str(self.pip_report),identity=identity(self.pip_report)),
                    global_original_oracle_lock=str(self.global_oracle_lock),
                    existing_installed_environment=True,new_installation_claimed=False)

    @contextmanager
    def oracle_guard(self,stage):
        names={"fresh-f64-reference","capture-fresh-reference8","capture-fresh-reference300",
               "capture-fresh-f64-clone-reference"}
        if stage["name"] not in names:
            yield dict(oracle_capture=False);return
        script=Path(stage["argv"][4])
        need(script.name in ("collect_reference.py","probe_reference.py","reference.py"),
             "explicit complete original reference collector")
        local_lock=script.parents[2]/"build/strict-oracle.lock"
        record=dict(oracle_capture=True,global_lock=str(self.global_oracle_lock),
                    original_collector_lock=str(local_lock),original_collector_unchanged=True)
        if local_lock==self.global_oracle_lock:
            record["outer_lock_needed"]=False
            yield record;return
        need(self.global_oracle_lock.parent.is_dir(),"actual shared Oracle lock directory")
        with self.global_oracle_lock.open("a+b") as stream:
            fcntl.flock(stream.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            record.update(outer_lock_needed=True,outer_lock_acquired=True)
            try:yield record
            finally:fcntl.flock(stream.fileno(),fcntl.LOCK_UN)
