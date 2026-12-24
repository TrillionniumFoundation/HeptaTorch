def build_binding(directory, inputs):
    current_profile.admit_build(directory, inputs.bind)
    return sha(inputs.bind(directory / "build.json"))
