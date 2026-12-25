def profile_phase_command(repository, scope, W, label, interpreter):
    def entry(role, site=False):
        flags = ["-I", "-B"] if site else ["-I", "-S", "-B"]
        return [interpreter, *flags, str(repository / W["programs"][role]["path"])]
    if label == "python-source":
        return entry("python_source") + ["--repository", str(repository),
                                         "--output", str(scope / "python-source")]
    if label in ("build", "read"):
        pin = W["inputs"]["build"]
        result = entry("build") + [
            "--mode", label, "--profile", PROFILE, "--repository", str(repository),
            "--input", str(repository / pin["path"]), "--input-sha256", pin["sha256"],
            "--output", str(scope / "profile")]
        if label == "build":
            result += ["--retained-root", str(repository.parent / RETAINED)]
        return result
    if label == "install":
        return entry("installer") + ["--repository", str(repository),
            "--profile-root", str(scope / "profile"), "--output", str(scope / "installation"),
            "--profile", PROFILE]
    need(label == "functional", "fixed ordinary functional stage")
    return entry("functional", site=True) + ["--installation", str(scope / "installation"),
                                             "--output", str(scope / "functional")]

