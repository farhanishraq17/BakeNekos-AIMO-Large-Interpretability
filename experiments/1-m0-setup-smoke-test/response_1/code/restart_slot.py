"""Stop one fleet worker and its vLLM server on this node, so node.sh restarts it on new code.

Workers started before fleet.py handled SIGTERM die without stopping their server (it runs in its
own session) or releasing their lease, so this stops the server's process group first, then the
worker, then removes the worker's leases. Run inside the allocation:  restart_slot.py <job> <slot>
"""
import os, signal, sys, time
from pathlib import Path

job, slot = sys.argv[1], sys.argv[2]
me, procs = os.getuid(), {}
for d in Path("/proc").iterdir():
    if not d.name.isdigit():
        continue
    try:
        if d.stat().st_uid != me:
            continue
        cmd = (d / "cmdline").read_bytes().split(b"\0")
        env = dict(x.split(b"=", 1) for x in (d / "environ").read_bytes().split(b"\0") if b"=" in x)
        ppid = int((d / "stat").read_text().rsplit(")", 1)[1].split()[1])
    except (OSError, ValueError):
        continue
    procs[int(d.name)] = (cmd, env, ppid)
workers = [p for p, (c, e, _) in procs.items() if any(x.endswith(b"fleet.py") for x in c) and b"worker" in c
           and c[c.index(b"--slot") + 1].decode() == slot and e.get(b"SLURM_JOB_ID", b"").decode() == job]
for w in workers:
    # the worker first, so it cannot record the aborts its server answers while stopping, nor
    # start a replacement server; then every server it started (re-read: one may be new)
    os.kill(w, signal.SIGKILL)
    print(f"killed worker {w}")
    time.sleep(2)
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            c = (d / "cmdline").read_bytes().split(b"\0")
            env = dict(x.split(b"=", 1) for x in (d / "environ").read_bytes().split(b"\0") if b"=" in x)
        except OSError:
            continue
        if b"serve" in c and env.get(b"SLURM_JOB_ID", b"").decode() == job and \
                env.get(b"CUDA_VISIBLE_DEVICES", b"").decode() == procs[w][1].get(b"CUDA_VISIBLE_DEVICES", b"").decode():
            pg = os.getpgid(int(d.name))
            if pg == int(d.name):
                print(f"stop server pgid {pg}")
                os.killpg(pg, signal.SIGTERM)
                time.sleep(20)
                try:
                    os.killpg(pg, signal.SIGKILL)
                except ProcessLookupError:
                    pass
host = os.uname().nodename.split(".")[0]
fleet_dir = Path(__file__).resolve().parents[3] / "data" / "fleet"
leases = fleet_dir / "leases"
for d in leases.iterdir() if leases.exists() else []:
    owner = d / "owner"
    if owner.exists() and owner.read_text().strip() == f"{host}-{job}-{slot}":
        for f in d.iterdir():
            f.unlink()
        d.rmdir()
        print(f"released {d.name}")
# Its helper slots too (fleet.py, helping): a request claim is live only while its claimer's slot
# is, so the requests the killed worker held are free for the owner at once, not after 20 minutes.
for d in fleet_dir.glob("help/*/h*"):
    if d.parent.name.startswith("."):           # a done unit's, being removed
        continue
    try:
        if (d / "owner").read_text().strip() == f"{host}-{job}-{slot}":
            for f in d.iterdir():
                f.unlink()
            d.rmdir()
            print(f"released helper slot {d.parent.name}/{d.name}")
    except OSError as exc:
        print(f"helper slot {d.parent.name}/{d.name} left as it is: {exc!r}")
