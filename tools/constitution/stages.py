"""UUD 1945 as amended by the First (1999), Second (2000) and Third (2001) Amendments, as separate dated versions.

    pdftotext <MK book>.pdf mk.txt
    python tools/constitution/stages.py --mk mk.txt [--write] [--commit]

Source of the amendment texts: the Constitutional Court (Mahkamah Konstitusi) publication of the original 1945 text
and the four amendment texts (Perubahan Pertama to Keempat), PDF at MK_URL below; the text layer is read with
pdftotext (no OCR). Each amendment's provisions are applied ayat by ayat to the previous version: an amended or
inserted ayat replaces or adds that ayat; ayat not named stay as they were; an article without numbered ayat is
replaced whole. The base is the original text held in uud-1945/ at commit 235537282 (1945-08-18).

Checks (printed): every ayat each amendment sets equals the text in the repository's current uud-1945/ files
(letters and digits, case-folded; the book's text layer drops line-break hyphens) and applying the Fourth
Amendment to the 2001 version gives the current uud-1945/ articles. Ayat wording in the output files is taken
from the repository's own files (current text for amended ayat, original text for the rest), so the versions use
the same spelling and punctuation as uud-1945/.

--write  creates uud-1945/versions/<in-force date>/ (one .md per article, as uud-1945/) and its README.md.
--commit makes one commit per version, oldest first, author = the amendment, author date noon WIB (+0700)
         on the in-force day, committer Lexifina, committer date now.
Standard library only.
"""
import argparse, hashlib, os, re, subprocess, sys

ROOT = os.environ.get('UUD_REPO') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MK_URL = ('https://www.mkri.id/public/content/infoumum/regulation/pdf/'
          'UUD%2045%2C%20UU%20MK%2C%20UU%20MK%20perubahan%20baru.pdf')
ORIG = '235537282'
AMS = [  # (heading word, in-force date, name, email local part)
    ('PERTAMA', '1999-10-19', 'Perubahan Pertama UUD 1945', 'perubahan-pertama-uud-1945'),
    ('KEDUA', '2000-08-18', 'Perubahan Kedua UUD 1945', 'perubahan-kedua-uud-1945'),
    ('KETIGA', '2001-11-09', 'Perubahan Ketiga UUD 1945', 'perubahan-ketiga-uud-1945'),
    ('KEEMPAT', '2002-08-10', 'Perubahan Keempat UUD 1945', 'perubahan-keempat-uud-1945'),
]


def git(*a):
    return subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, check=True).stdout.decode('utf-8')


def norm(s):
    return re.sub(r'[^0-9a-z]', '', s.replace('­', '').lower())


def key(p):
    m = re.match(r'(\d+)([A-J]?)$', p)
    return (int(m.group(1)), m.group(2))


def fname(p):
    n, l = key(p)
    return 'pasal-%03d%s.md' % (n, l.lower())


def split_ayat(text, numbered_lines=False):
    """{n: text} for numbered ayat, or {0: text} for an article without ayat numbers."""
    if numbered_lines:
        out = {}
        for line in text.strip().split('\n'):
            m = re.match(r'\((\d+)\) ', line)
            if m:
                out[int(m.group(1))] = line
            elif out:
                out[max(out)] += '\n' + line
            else:
                return {0: text.strip()}
        return out or {0: text.strip()}
    pos, last = [], 0
    for m in re.finditer(r'\((\d+)\)\s', text):
        n = int(m.group(1))
        before = text[:m.start()].rstrip()
        if n > last and (not before or before[-1] in '.;:') and not re.search(r'ayat\s*$', before, re.I):
            pos.append((m.start(), n)); last = n
    if not pos or text[:pos[0][0]].strip():
        return {0: text.strip()}
    return {n: text[s:(pos[i + 1][0] if i + 1 < len(pos) else len(text))].strip() for i, (s, n) in enumerate(pos)}


def amendments(mk):
    t = open(mk, encoding='utf-8').read()
    out = []
    for word, *_ in AMS:
        m = re.search(r'PERUBAHAN %s UNDANG-UNDANG DASAR NEGARA REPUBLIK INDONESIA TAHUN 1945\s*\n\s*DENGAN RAHMAT' % word, t)
        body = t[m.end():]
        body = body[:re.search(r'Ditetapkan di Jakarta', body).start()]
        body = '\n'.join(l for l in body.split('\n') if not re.match(r'\s*(- \d+ -|! !)\s*$', l))
        body = re.sub(r'\s+', ' ', body)
        body = re.sub(r' - \d+ -?(?= |$)', ' ', body)
        body = body[re.search(r'sebagai berikut\s*[:.]', body).end():]
        body = re.split(r'Naskah perubahan ini merupakan|Perubahan tersebut diputuskan|ATURAN PERALIHAN', body)[0]
        body = re.sub(r'BAB [IVXL]+[A-Z]? [A-Z][A-Z ,/]*?(?= Pasal )', ' ', body)
        cands, last = [], (0, '')
        for c in re.finditer(r'(?<![a-z] )Pasal (\d+[A-J]?)\s+(?=\(\d+\)|[A-Z])', body):
            k = key(c.group(1))
            if k > last:
                cands.append(c); last = k
        arts = {}
        for i, c in enumerate(cands):
            end = cands[i + 1].start() if i + 1 < len(cands) else len(body)
            seg = re.sub(r'\s*BAB [IVXL]+[A-Z]? [A-Z ]+ Dihapus\.', '', body[c.end():end])
            seg = re.sub(r'\s*-\s*\d+\s*-?\s*$', '', seg.strip())
            arts[c.group(1)] = split_ayat(seg)
        out.append(arts)
    return out


def repo_files(rev):
    names = git('ls-tree', '--name-only', rev, 'uud-1945/').split()
    return {os.path.basename(n): git('show', '%s:%s' % (rev, n)) for n in names if n.endswith('.md')}


def clean_cur(f, n, txt):
    """Ayat text of the current file without chapter headings that the consolidated source left inside it."""
    if f == 'pasal-025.md':  # holds Pasal 25 and Pasal 25A run together
        m = re.search(r'Pasal 25A (.*?) WARGA NEGARA', txt)
        return {0: txt[:txt.index(' BAB IXA')], 'E': m.group(1)}
    txt = re.sub(r' Dihapus\.$', '', txt) if f == 'pasal-016.md' else txt
    return re.sub(r'(\s+BAB [IVXL]+[A-Z]?)?\s+[A-Z][A-Z ,/]{3,}$', '', txt)


# Pasal 23: the Third Amendment sets ayat (1)-(3) and moves the rest of the original article to Pasal 23A, 23C and
# 23E; the official single text (and the current uud-1945/pasal-023.md) has ayat (1)-(3) only, so it replaces the
# whole article.
REPLACE_WHOLE = {('KETIGA', '23')}
RENUM = {('pasal-003.md', 3): 2, ('pasal-003.md', 4): 3}  # Fourth Amendment renumbering of Pasal 3 ayat (3), (4)


def build(mk):
    ams = amendments(mk)
    orig = repo_files(ORIG)
    cur = repo_files('origin/main')
    cur_ay = {f: split_ayat(x, True) for f, x in cur.items() if f.startswith('pasal-')}
    state = {f: split_ayat(x, True) for f, x in orig.items() if f.startswith('pasal-')}
    log, stages, bad = [], [], 0
    for (word, date, *_), arts in zip(AMS, ams):
        ok = tot = 0
        for p, ay in arts.items():
            f = 'pasal-025e.md' if p == '25E' else fname(p)
            if 0 in ay or f not in state or 0 in state[f] or (word, p) in REPLACE_WHOLE:
                state[f] = {}
            for n, txt in ay.items():
                tot += 1
                body = re.sub(r'^\(\d+\)\s*', '', txt)
                if f == 'pasal-025e.md':
                    c = clean_cur('pasal-025.md', 0, cur['pasal-025.md'])['E']
                elif word == 'KEEMPAT' and f == 'pasal-003.md':
                    c = ''
                else:
                    m = RENUM.get((f, n), n) if word != 'KEEMPAT' else n
                    c = clean_cur(f, n, cur_ay.get(f, {}).get(m, ''))
                    c = re.sub(r'^\(\d+\)\s*', '', c)
                hit = bool(c) and norm(c) == norm(body)
                ok += hit
                if not hit:
                    log.append('%s Pasal %s (%s) differs: %s' % (word, p, n, body[:80]))
                text = c if hit else body
                state[f][n] = ('(%d) ' % n if n else '') + text
            state[f] = dict(sorted(state[f].items()))
        bad += tot - ok
        log.append('%s %s: %d articles, %d/%d ayat equal the current text' % (word, date, len(arts), ok, tot))
        stages.append({f: dict(v) for f, v in state.items()})
    # Fourth Amendment build (with its renumbering) against the current files
    final = {f: dict(v) for f, v in stages[-1].items()}
    final['pasal-003.md'] = {1: final['pasal-003.md'][1]} | {
        RENUM[('pasal-003.md', k)]: re.sub(r'^\(\d+\)', '(%d)' % RENUM[('pasal-003.md', k)], v)
        for k, v in final['pasal-003.md'].items() if k in (3, 4)}
    e = final.pop('pasal-025e.md')
    same, diff = 0, []
    for f, ay in cur_ay.items():
        want = norm(''.join(clean_cur(f, 0, x) if f != 'pasal-025.md' else '' for x in ay.values()))
        if f == 'pasal-025.md':
            cc = clean_cur(f, 0, cur[f]); want = norm(cc[0] + cc['E'])
            have = norm(''.join(final[f].values()) + ''.join(e.values()))
        else:
            have = norm(''.join(final.get(f, {}).values()))
        if have == want:
            same += 1
        else:
            diff.append(f)
    log.append('post-Fourth build = current text (letters/digits): %d/%d articles' % (same, len(cur_ay)))
    return stages[:3], log, diff, orig, cur


NAMES = {'PERTAMA': 'First', 'KEDUA': 'Second', 'KETIGA': 'Third'}
BLURB = {
    'PERTAMA': 'Pasal 5 ayat (1), 7, 9, 13 ayat (2) and (3), 14, 15, 17 ayat (2) and (3), 20 and 21.',
    'KEDUA': ('Pasal 18, 18A, 18B, 19, 20 ayat (5), 20A, 22A, 22B, 25E (Bab IXA), 26 ayat (2) and (3), '
              '27 ayat (3), 28A-28J (Bab XA), 30, 36A, 36B and 36C.'),
    'KETIGA': ('Pasal 1 ayat (2) and (3), 3 ayat (1), (3) and (4), 6, 6A ayat (1), (2), (3) and (5), 7A, 7B, 7C, '
               '8 ayat (1) and (2), 11 ayat (2) and (3), 17 ayat (4), 22C, 22D, 22E, 23, 23A, 23C, 23E, 23F, 23G, '
               '24 ayat (1) and (2), 24A, 24B and 24C.'),
}


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def files_for(stage, orig):
    out = {f: x for f, x in orig.items() if not f.startswith('pasal-')}
    for f, ay in stage.items():
        out[f] = '\n'.join(ay.values()) + '\n'
    return out


def readme(i, mk_sha):
    word, date, name, _ = AMS[i]
    return (f"# UUD 1945 as amended by the {NAMES[word]} Amendment ({date[:4]})\n\n"
            f"Undang-Undang Dasar Negara Republik Indonesia Tahun 1945 as in force from {date} until the next "
            f"amendment, as a historical version. The text in force today is in `uud-1945/` (one level up).\n\n"
            f"- {name} (Perubahan {word.title()}), adopted by the Majelis Permusyawaratan Rakyat on {date} and in "
            f"force on the day it was adopted (its closing words: \"mulai berlaku pada tanggal ditetapkan\").\n"
            f"- Articles changed or inserted: {BLURB[word]}\n"
            "- Built from the original text in `uud-1945/` as first committed (18 August 1945) by applying the First"
            + (" to " + NAMES[word] if i else "") + " Amendment ayat by ayat: an ayat the amendment sets replaces "
            "or adds that ayat, ayat it does not name stay as they were, an article without numbered ayat is "
            "replaced whole. Pasal 23 is replaced whole by the Third Amendment, which moved its other ayat to Pasal "
            "23A, 23C and 23E. Numbering is the amendment's own (Pasal 25E, Pasal 3 ayat (3) and (4)); the Fourth "
            "Amendment (2002) renumbered them Pasal 25A and Pasal 3 ayat (2) and (3).\n"
            "- The Penjelasan (Elucidation) was still part of the text in this period: see `uud-1945/penjelasan/`.\n"
            f"- Source of the amendment texts: Mahkamah Konstitusi, original text and Perubahan Pertama to Keempat, "
            f"{MK_URL} (sha256 {mk_sha}), text layer. Every ayat set by an amendment equals the wording of "
            "`uud-1945/` (letters and digits compared); the wording here is taken from those files.\n"
            "- Rebuild: `python tools/constitution/stages.py --mk <pdftotext output of the PDF> --write`.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mk', required=True)
    ap.add_argument('--pdf-sha', default='')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    stages, log, diff, orig, cur = build(a.mk)
    print('\n'.join(log))
    print('differ:', ' '.join(diff))
    if not (a.write or a.commit):
        return
    for i, st in enumerate(stages):
        word, date, name, mail = AMS[i]
        d = os.path.join(ROOT, 'uud-1945', 'versions', date)
        fs = files_for(st, orig)
        fs['README.md'] = readme(i, a.pdf_sha)
        for f, x in fs.items():
            write(os.path.join(d, f), x)
        print('wrote', d, len(fs), 'files')
        if not a.commit:
            continue
        git('add', 'uud-1945/versions/' + date, 'tools/constitution')
        msg = (f"UUD 1945 as amended by the {NAMES[word]} Amendment ({date[:4]})\n\n"
               f"{name}, adopted by the MPR on {date}, applied ayat by ayat to the text then in force: "
               f"{BLURB[word]} Held as a historical version in uud-1945/versions/{date}/; the current text in "
               f"uud-1945/ is unchanged.\n\nIn-force: {date}\nSource: {MK_URL}\nKind: constitution\n")
        env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail + '@mpr.invalid',
                   GIT_AUTHOR_DATE=date + 'T12:00:00+07:00', GIT_COMMITTER_NAME='Lexifina',
                   GIT_COMMITTER_EMAIL='indonesia-law@lexifina.com')
        env.pop('GIT_COMMITTER_DATE', None)
        subprocess.run(['git', '-C', ROOT, '-c', 'user.name=Lexifina', '-c', 'user.email=indonesia-law@lexifina.com',
                        'commit', '-q', '-F', '-'], input=msg.encode('utf-8'), env=env, check=True)



if __name__ == '__main__':
    main()
