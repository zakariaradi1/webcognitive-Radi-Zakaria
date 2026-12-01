"""Démarrage local : python launch.py puis http://127.0.0.1:8000."""
import argparse
import os
os.environ.setdefault('OMP_NUM_THREADS','4')
os.environ.setdefault('MKL_NUM_THREADS','4')
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
def main():
    p=argparse.ArgumentParser(description='WebCognitive - serveur local')
    p.add_argument('--port',type=int,default=8000)
    args=p.parse_args()
    import uvicorn
    uvicorn.run('src.backend.app:app',host='127.0.0.1',port=args.port,workers=1)
if __name__=='__main__':main()
