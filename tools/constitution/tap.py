"""Split Ketetapan MPR No. I/MPR/2003 (text layer of the MPR Secretariat General edition, 2011) into pembukaan.md,
pasal-001..007.md and penutup.md.   python tap.py TEXT OUTDIR"""
import os, re, sys
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
a = next(i for i, l in enumerate(L) if l.strip() == 'KETETAPAN' and 'MAJELIS' in L[i + 1])
b = next(i for i in range(a, len(L)) if L[i].strip().startswith('Feisal, S.Pd.')) + 1
lines = [l.strip() for l in L[a:b] if l.strip() and not re.fullmatch(r'- \d+ -', l.strip())]
NEW = re.compile(r'^(\d+\.|[a-z]\.|\(\d+\)|Pasal \d+$|Menimbang|Mengingat|Memperhatikan|MEMUTUSKAN|Menetapkan|DENGAN RAHMAT|'
                 r'MAJELIS PERMUSYAWARATAN|Ditetapkan di|pada tanggal|Ketua,|Wakil Ketua,)')
JOINS = []


def join(prev, nxt):
    """Join a wrapped line. A word broken at the line end ('ke-' + 'lembagaan') is joined without the hyphen, except
    reduplications and capitalised parts ('Undang-' + 'Undang', 'anak-' + 'anak'), which keep it."""
    m = re.search(r'(\w+)-$', prev)
    if m and re.match(r'[a-z]', nxt) and not nxt.startswith(m.group(1).lower()[:3]):
        JOINS.append(m.group(1) + '|' + nxt.split()[0]); return prev[:-1] + nxt
    return prev + ('' if prev.endswith('-') else ' ') + nxt


parts, name, cur = [], 'pembukaan', []
for l in lines:
    m = re.fullmatch(r'Pasal (\d+)', l)
    if m:
        parts.append((name, cur)); name = 'pasal-%03d' % int(m.group(1)); cur = ['# Pasal %s' % m.group(1)]; continue
    if l.startswith('Ditetapkan di'):
        parts.append((name, cur)); name = 'penutup'; cur = []
    if cur and not cur[-1].startswith('#') and not NEW.match(l) and not re.search(r'[;:.,]$', cur[-1]) or (
            cur and cur[-1].endswith('-') and not cur[-1].endswith(' -')):
        cur[-1] = join(cur[-1], l)
    else:
        cur.append(l)
parts.append((name, cur))
os.makedirs(sys.argv[2], exist_ok=True)
for n, c in parts:
    open(os.path.join(sys.argv[2], n + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(c) + '\n')
W = lambda t: re.findall(r'\w+', t)
text = '\n'.join(lines)
for jn in JOINS:  # the same line-end joins, applied to the source text
    x, y = jn.split('|')
    text = re.sub(re.escape(x) + r'-\n' + re.escape(y), x + y, text, count=1)
src = W(text)
print('line-end words joined:', len(JOINS), ' '.join(JOINS)[:600]); got = W('\n'.join(l for n, c in parts for l in c))
src = [w for k, w in enumerate(src) if not (w == 'Pasal' and k + 1 < len(src) and src[k + 1].isdigit() and re.search(r'\nPasal ' + src[k + 1] + r'\n', text))] if False else src
print([n for n, _ in parts], 'words', len(got), 'source', len(src), 'equal', got == src)
if got != src:
    import difflib
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, src, got, autojunk=False).get_opcodes():
        if op != 'equal':
            print(op, src[max(0, a1 - 2):a2 + 2], got[b1:b2])
