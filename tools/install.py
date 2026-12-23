# Writes all finished translations into the game. Originals are kept in ../backup.
# python install.py [--dry]
import sys,os,io,glob,subprocess,warnings
warnings.filterwarnings('ignore')
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import reinsert
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dry='--dry' in sys.argv
games=[a for a in sys.argv[1:] if a.startswith('GS')] or ['GS1','GS2','GS3']
total_issues=0
for game in games:
  keys=sorted(set('_'.join(os.path.basename(x)[:-5].split('_')[1:-1]) for x in glob.glob(W+f'/tags/{game}_*.json')))
  for k in keys:
    n,errs=reinsert.build(W,game,k,write=not dry,log=lambda s:print(s))
    iss=sum(len(v) for v in errs.values()); total_issues+=iss
    print(f'{game}/{k}: {n} mesaj {"(deneme)" if dry else "yazildi"}, {iss} sorun')
    for nm,es in errs.items():
        for e in es[:10]: print('   ',nm,e)
  if glob.glob(W+f'/bins/tr_{game.lower()}_*'):
    subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'bins.py'),'check' if dry else 'write',game])
print('toplam sorun:',total_issues)

subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'menu.py'),'check' if dry else 'write'])
