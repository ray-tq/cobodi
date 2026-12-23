"""Ephemeral synthetic UI, no live provider transport or worker."""
from pathlib import Path
from tempfile import TemporaryDirectory
import uvicorn
from backend.app import create_app
from scripts.activity_fixture import seed

if __name__=="__main__":
    with TemporaryDirectory() as folder:
        app=create_app(Path(folder)/"demo.db")
        seed(app)
        uvicorn.run(app,host="127.0.0.1",port=8766,access_log=False,lifespan="off")
