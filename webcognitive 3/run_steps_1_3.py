"""Commande unique de reproduction des étapes 1 à 3."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--offline',action='store_true',help='Modèle déjà téléchargé requis')
p.add_argument('--skip-comparison',action='store_true')
args=p.parse_args()
env=os.environ.copy()
env.setdefault('OMP_NUM_THREADS','4');env.setdefault('MKL_NUM_THREADS','4')
commands=[['src/parsing/parse.py'],['src/audit.py'],['src/chunking/chunk_embed.py']+(['--offline'] if args.offline else []),['src/chunking/evaluate.py']]
if not args.skip_comparison:commands.append(['src/chunking/compare_embeddings.py'])
commands += [['src/verify.py'],['-m','unittest','discover','-s','tests','-v']]
for command in commands:
    print('Exécution :', ' '.join(command),flush=True)
    subprocess.run([sys.executable,*command],cwd=ROOT,env=env,check=True)
