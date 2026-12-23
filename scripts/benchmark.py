"""Targets on local test host: warm feed <100 ms, aggregates <750 ms, cold <2 s."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime,timedelta
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
import sqlite3
import tracemalloc
from fastapi.testclient import TestClient
from backend.app import create_app
from foundation.imports import FileAdapter

for n in (1000,5000,10000):
    with TemporaryDirectory() as folder:
        path=Path(folder)/'bench.db'
        app=create_app(path)
        head='external_id,sport,start_utc,duration_s,distance_m\n'
        data=''.join(f'{i},run,{datetime(2024,12,31)-timedelta(hours=8*i):%Y-%m-%dT%H:%M:%SZ},1300,3200\n' for i in range(n))
        def add(text):
            with closing(sqlite3.connect(path)) as db:
                FileAdapter(db,'local').ingest((head+text).encode(),'csv',1)
        add(data)
        def run(c,url):
            t=perf_counter()
            r=c.get('/api/v1/activity/'+url)
            assert r.status_code==200
            return round((perf_counter()-t)*1000,1)
        print(n)
        for url in ['list?offset=50','overview','calendar?anchor=2024-12-30','calendar?mode=month&anchor=2024-12-30','recap?mode=month&anchor=2024-12-30']:
            c=TestClient(create_app(path),base_url='http://127.0.0.1')
            print(url,run(c,url),median(run(c,url) for _ in range(5)))
            c.close()
        c=TestClient(create_app(path),base_url='http://127.0.0.1')
        tracemalloc.start()
        run(c,'list')
        print('Python peak MiB',round(tracemalloc.get_traced_memory()[1]/1048576,1))
        tracemalloc.stop()
        with ThreadPoolExecutor(1) as pool:
            f=pool.submit(add,'extra,run,2025-01-01T00:00:00Z,600,2000\n')
            print('concurrent read',run(c,'list'))
            f.result()
        assert c.get('/api/v1/activity/list').json()['total']==n+1
        c.close()
