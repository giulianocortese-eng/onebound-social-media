from release_gate import release
def handoff(manifest, schedule):
    """No scheduling callback is invoked unless the release gate succeeds."""
    release(manifest)
    return schedule(manifest)
