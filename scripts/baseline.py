from pathlib import Path
import sys,json,time,os,platform
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import *
loss=-sample(42,10000)@np.full(4,.25)
times=[]
for i in range(30):
    start=time.perf_counter_ns()
    out=forecast_numpy(loss,.975); assert out.shape==(9500,2)
    times.append((time.perf_counter_ns()-start)/1e6)
doc=dict(host=platform.processor(),cores=os.cpu_count(),os=platform.system(),python=platform.python_version(),
    numpy=np.__version__,samples_ms=times,p50_p95_p99=np.percentile(times,[50,95,99]).tolist())
print(doc['p50_p95_p99'])
Path('docs/baseline.json').write_text(json.dumps(doc,indent=2),encoding='utf8')
