from pathlib import Path
import sys,json,time,os,platform
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import *
loss=-sample(42,10000)@np.full(4,.25)
reference=forecast_numpy(loss,.975)
t=time.perf_counter()
first=forecast(loss,.975)
cold=time.perf_counter()-t
np.testing.assert_allclose(reference,first,atol=1e-12,rtol=1e-10)
times=[]
for i in range(30):
    start=time.perf_counter_ns()
    out=forecast(loss,.975)
    times.append((time.perf_counter_ns()-start)/1e6)
doc=dict(host=platform.processor(),cores=os.cpu_count(),os=platform.system(),python=platform.python_version(),
    numpy=np.__version__,samples_ms=times,p50_p95_p99=np.percentile(times,[50,95,99]).tolist())
full=[]
for i in range(30):
    t=time.perf_counter_ns()
    obj=analyze(seed=i)
    full.append((time.perf_counter_ns()-t)/1e6)
default=analyze()
doc.update(first_s=cold,full_ms=full,full_percentiles=np.percentile(full,[50,95,99]).tolist(),max_abs=float(np.max(abs(first-reference))),variance_ratio=default["ratio"],stratified=default["stratified"])
print(doc["stratified"],cold,doc["full_percentiles"],doc["max_abs"],doc["variance_ratio"])
print(doc['p50_p95_p99'])
Path('docs/stratified.json').write_text(json.dumps(doc,indent=2),encoding='utf8')
assert np.median(times)<14
