"""Serial runner helpers. BSD/macOS peak physical footprint if available."""
import time, resource, os, sys, shutil, ctypes
from pathlib import Path
from datetime import datetime, timezone

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def space():
    if shutil.disk_usage('.').free < 4_010_000_000:
        raise SystemExit('Low disk. Stopped at checkpoint.')
    if rss() > 1000:
        raise SystemExit('Memory guard. Stopped at checkpoint.')

def rss():
    unit=1 if sys.platform=='darwin' else 1024
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*unit/2**20,3)

def footprint():
    if sys.platform=='darwin':
        # Darwin rusage_info_v4, uuid followed by uint64_t fields
        buf=(ctypes.c_uint64*64)()
        if ctypes.CDLL(None).proc_pid_rusage(os.getpid(),4,ctypes.byref(buf))==0:
            return round(buf[2+28]/2**20,3)
    return None

def next_process():
    # No child. Reset the interpreter and preserve inherited descriptors.
    os.execv(sys.executable,[sys.executable,'-B',*sys.argv])

def timed(fn):
    t,w=time.perf_counter(),time.process_time()
    result=fn()
    cost=dict(seconds=round(time.perf_counter()-t,6),cpu_s=round(time.process_time()-w,6),
              footprint_MiB=footprint(),maxrss_MiB=rss())
    return result,cost

def inputs(tag):
    return [Path('cells',tag+s) for s in ('.sp','.json')]

def tags():
    return [p.stem for p in sorted(Path('cells').glob('*.sp'))]
