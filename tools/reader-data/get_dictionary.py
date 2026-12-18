# Downloads the JMdict/JMnedict/KANJIDIC2 database (from the jamdict-data package on PyPI) and unpacks it
# to work/jamdict.db. About 55 MB to download, 350 MB on disk. Needs internet access to pypi.org.
import paths
import glob, lzma, os, shutil, subprocess, sys, tarfile, tempfile
if os.path.exists(paths.JAMDICT):
    print('already there:', paths.JAMDICT); sys.exit(0)
tmp = tempfile.mkdtemp()
subprocess.check_call([sys.executable, '-m', 'pip', 'download', 'jamdict-data', '--no-deps', '--no-binary', ':all:', '-d', tmp])
tgz = glob.glob(os.path.join(tmp, 'jamdict_data-*.tar.gz'))[0]
with tarfile.open(tgz) as t:
    m = [x for x in t.getmembers() if x.name.endswith('jamdict.db.xz')][0]
    with lzma.open(t.extractfile(m)) as src, open(paths.JAMDICT, 'wb') as dst:
        shutil.copyfileobj(src, dst)
shutil.rmtree(tmp, ignore_errors=True)
print('dictionary ready:', paths.JAMDICT, round(os.path.getsize(paths.JAMDICT) / 1e6), 'MB')
