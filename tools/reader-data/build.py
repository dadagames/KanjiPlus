# One command to refresh the reader data after the stories change:
#   python3 tools/reader-data/build.py
# 1. extract.py  reads every story and sentence from index.html            -> work/sents.json
# 2. tok.py      splits each sentence into words with UniDic (fugashi)      -> work/morph.pkl
# 3. encode.py   works out meanings and grammar, writes the compact data   -> work/rd_data.json
# 4. inject.py   puts that data back into index.html
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def run(script):
    print('\n==', script)
    p = subprocess.run([sys.executable, os.path.join(HERE, script)], capture_output=True, text=True)
    out = p.stdout + p.stderr
    print('\n'.join(out.strip().split('\n')[-6:]))
    if p.returncode:
        raise SystemExit(script + ' failed')
    return out
run('extract.py')
run('tok.py')
out = run('encode.py')
if ' bad 0' not in out:
    raise SystemExit('encode.py reported sentences it could not analyse (see "bad" above). index.html was NOT changed.')
run('inject.py')
print('\nDone. Open index.html and check a story in the reader, then commit.')
