"""Reconstruct the preceding source layout from the complete archived cold build."""
import argparse, hashlib, json, os, stat
from pathlib import Path

def pin(b): return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
def enc(v): return (json.dumps(v, sort_keys=True, indent=2) + "\n").encode()

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--session", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args(); a.output.mkdir(parents=True, exist_ok=False); inputs = {}; products = []
    def read(p):
        s = p.lstat(); assert stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not p.is_symlink()
        ph = [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
        b = p.read_bytes(); inputs[str(p)] = {"physical": ph, **pin(b)}; return b
    def copy(p, target, wanted, mode=0o644):
        b = read(p); assert pin(b)["sha256"] == wanted
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
        target.chmod(mode); assert target.read_bytes() == b
        products.append({"path": target.relative_to(a.output).as_posix(), **pin(b), "mode": mode})
    read(Path(__file__).resolve()); old = a.session / "baseline-cold-v1/native"
    manifest_raw = read(old / "manifest.json"); manifest = json.loads(manifest_raw)
    assert pin(manifest_raw)["sha256"] == "77e25ea58c69e24ed3ea6ddad2e875d3c66a7051e21852bbfee0116065274a01"
    assert manifest["runtime"]["sha256"] == "cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764"
    assert len(manifest["units"]) == 31
    source = a.output / "candidate/tools/current_runtime/source"
    copy(old / "manifest.json", source / "manifest.json", pin(manifest_raw)["sha256"])
    copy(old / "runtime.hepta", source / "runtime.hepta", manifest["runtime"]["sha256"])
    for row in manifest["units"]:
        assert row["path"] == "units/" + row["name"] + ".hepta"
        copy(old / (row["name"] + ".hepta"), source / row["path"], row["sha256"])
    original_candidate = a.session / "materialized-v1/candidate"
    for name, wanted in [("tools/current_runtime/build.py", "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),
                         ("tools/stack_budget/inspect_stack.py", "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")]:
        copy(original_candidate / name, a.output / "candidate" / name, wanted)
    for name, wanted in [("stack-module-compiler", "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
                         ("stack-linker-session", "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")]:
        copy(old / "toolchain" / name, a.output / "toolchain" / name, wanted, 0o500)
    for name, row in inputs.items():
        p = Path(name); s = p.lstat()
        assert [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns] == row["physical"]
        assert pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    report = {"status": "PASS_COMPLETE_PRECEDING_SOURCE_RECOVERY", "products": products,
              "source_manifest_products": 33, "builder_and_inspector": 2, "toolchain_files": 2,
              "inputs": inputs, "all_inputs_unchanged": True, "historical_identity_transferred": False,
              "native_executed": False, "compiler_executed": False, "Torch_executed": False}
    raw = enc(report)
    with (a.output / "report.json").open("xb") as f: f.write(raw); f.flush(); os.fsync(f.fileno())
    print(json.dumps({"status": report["status"], "products": len(products), "report": pin(raw)}))

if __name__ == "__main__": main()
