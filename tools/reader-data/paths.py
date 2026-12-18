# Shared locations for the reader-data tools. Importing this module also moves the working
# directory to tools/reader-data/work/, where the intermediate files live (sents.json, morph.pkl …).
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
WORK = os.path.join(HERE, 'work')
os.makedirs(WORK, exist_ok=True)
INDEX = os.environ.get('KP_INDEX') or os.path.join(ROOT, 'index.html')
JAMDICT = os.environ.get('JAMDICT_DB') or os.path.join(WORK, 'jamdict.db')
os.chdir(WORK)
