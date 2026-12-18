# Writes work/rd_data.json into index.html (the <script type="application/json" id="rdData"> block).
import paths
import sys
DB, DE = '<script type="application/json" id="rdData">', '</script>\n'
data = open('rd_data.json', encoding='utf8').read()
data = data.replace('</', '<\\/').replace('<!--', '<\\!--')
s = open(paths.INDEX, encoding='utf8').read()
if DB not in s:
    raise SystemExit('The rdData block was not found in ' + paths.INDEX + ' - is this the KanjiPlus index.html?')
i = s.index(DB)
j = s.index(DE, i) + len(DE)
new = s[:i] + DB + data + DE + s[j:]
open(paths.INDEX, 'w', encoding='utf8').write(new)
print('reader data written to', paths.INDEX, '(%d bytes of data)' % len(data))
