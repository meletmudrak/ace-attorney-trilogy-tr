# Puts the original (pre-translation) files back into the game.
import os,glob,shutil
from extract import R
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in glob.glob(W+'/backup/GS*/*'):
    game=os.path.basename(os.path.dirname(f))
    shutil.copy2(f,R+game+'/scenario/'+os.path.basename(f)); print('geri yuklendi',game,os.path.basename(f))

for f in glob.glob(W+'/backup/menu/*'):
    shutil.copy2(f,R+'menu/text/'+os.path.basename(f)); print('geri yuklendi menu',os.path.basename(f))
