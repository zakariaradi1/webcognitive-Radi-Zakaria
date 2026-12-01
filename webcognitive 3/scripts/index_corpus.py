from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.backend.service import CorpusService
if __name__=='__main__':print(json.dumps(CorpusService().index(),ensure_ascii=False,indent=2))
