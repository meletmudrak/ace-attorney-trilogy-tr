# Usage: python check.py <chunk_name>   (e.g. GS1_sc2_2_text_00)
import sys,os,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
sys.path.insert(0,os.path.dirname(__file__))
import warnings; warnings.filterwarnings('ignore')
import reinsert
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for name in sys.argv[1:]:
    res,errs=reinsert.process(W,name)
    print(f'{name}: {len(res or {})} messages OK-parsed, {len(errs)} issues')
    for e in errs: print('  ',e)
