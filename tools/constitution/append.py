"""UUD 1945: the Elucidation (Penjelasan) of the original text and status notes, for the constitutions work order.

    python tools/constitution/append.py --src DIR [--commit]

1. uud-1945/penjelasan/: the Penjelasan Undang-Undang Dasar Negara Indonesia, part of the original 1945 text as
   published (Berita Republik Indonesia Tahun II No. 7, 1946) until the Fourth Amendment's Aturan Tambahan Pasal II
   (2002) declared that the Constitution consists of the Preamble and the articles. Source: JDIH Kementerian
   Keuangan full text, https://jdih.kemenkeu.go.id/api/download/fulltext/1945/UUDTAHUN~1945UUDPenj.htm; the page's
   paragraphs are kept as printed (spelling as in the source), in three files by its own headings: umum.md (UMUM),
   sistem-pemerintahan.md (SISTIM PEMERINTAHAN NEGARA) and pasal-demi-pasal.md (PENJELASAN SEPASAL DEMI SEPASAL).
2. uud-1945/notes.json: status of the Penjelasan and of the time-limited transitional rules, with sources, and one
   line about it in uud-1945/README.md.
3. ketetapan-mpr/2003/001-.../: Ketetapan MPR No. I/MPR/2003 (review of the material and legal status of the MPRS
   and MPR decrees of 1960-2002), named by Aturan Tambahan Pasal I. Not regenerated here: tools/constitution/tap.py
   splits the text layer of the MPR Secretariat General edition (2011, peraturan.bpk.go.id/Download/86368/...)
   into pembukaan.md, pasal-001..007.md and penutup.md and checks every word against it.
4. uud-1945/versions/1999-10-19, 2000-08-18, 2001-11-09/: the text as amended by the First, Second and Third
   Amendments, one dated commit each. Not regenerated here: tools/constitution/stages.py builds and checks them.
Standard library only.
"""
import argparse, hashlib, html, json, os, re, subprocess, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
URL = 'https://jdih.kemenkeu.go.id/api/download/fulltext/1945/UUDTAHUN~1945UUDPenj.htm'
HEADS = {'UMUM': 'umum', 'SISTIM PEMERINTAHAN NEGARA': 'sistem-pemerintahan',
         'PENJELASAN SEPASAL DEMI SEPASAL': 'pasal-demi-pasal'}


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def paragraphs(raw):
    t = raw.decode('cp1252', 'replace')
    ps = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
          for x in re.split(r'<P[^>]*>|<BR>|<br>|<p[^>]*>', t)]
    return [p for p in ps if p]


def penjelasan(src):
    path = os.path.join(src, 'UUDTAHUN~1945UUDPenj.htm')
    if not os.path.exists(path):
        with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
            open(path, 'wb').write(r.read())
    raw = open(path, 'rb').read()
    ps = paragraphs(raw)
    assert ps[0] == 'PENJELASAN UNDANG-UNDANG DASAR NEGARA INDONESIA', ps[0]
    parts, cur = {}, None
    for p in ps[1:]:
        if p in HEADS:
            cur = HEADS[p]; parts[cur] = [p]
        elif cur:
            parts[cur].append(p)
    folder = os.path.join(ROOT, 'uud-1945', 'penjelasan')
    for name, lines in parts.items():
        write(os.path.join(folder, name + '.md'), '# %s\n\n%s\n' % (lines[0], '\n\n'.join(lines[1:])))
    write(os.path.join(folder, 'README.md'),
          '# Penjelasan Undang-Undang Dasar Negara Indonesia\n\nThe Elucidation of the original Undang-Undang Dasar 1945, '
          'published with it (Berita Republik Indonesia Tahun II No. 7, 1946). It ceased to be part of the Constitution '
          'with the Fourth Amendment (10 August 2002): Aturan Tambahan Pasal II provides that the Constitution consists '
          'of the Preamble and the articles. Kept as part of the original text.\n\n'
          '- Source: JDIH Kementerian Keuangan, <%s> (sha256 `%s`); spelling as in the source\n'
          '- [umum.md](umum.md) UMUM\n- [sistem-pemerintahan.md](sistem-pemerintahan.md) Sistim pemerintahan Negara\n'
          '- [pasal-demi-pasal.md](pasal-demi-pasal.md) Penjelasan sepasal demi sepasal\n'
          % (URL, hashlib.sha256(raw).hexdigest()))
    return sum(len(v) - 1 for v in parts.values())


NOTES = {
    'status': [
        {'provision': 'Penjelasan (Elucidation) of the 1945 text', 'state': 'repealed',
         'by': 'Perubahan Keempat UUD 1945, Aturan Tambahan Pasal II (the Constitution consists of the Preamble and the articles)',
         'date': '2002-08-10', 'source': 'https://pusdik.mkri.id/materi/materi_294_Buku%20Saku%20UUD%201945%20dan%20UU%20MK_2020.pdf'},
        {'provision': 'Aturan Tambahan Pasal I', 'state': 'spent',
         'by': 'Ketetapan MPR Nomor I/MPR/2003 (review of MPRS and MPR decrees 1960-2002), adopted at the 2003 MPR session',
         'date': '2003-08-07', 'source': 'https://peraturan.bpk.go.id/Download/86368/ketetapan-mpr-ri-nomor-i-mpr-2003-1325650924.pdf'},
    ],
    'notes': [],
}
LINE = ('Status notes (Penjelasan no longer part of the Constitution since 2002; Aturan Tambahan Pasal I spent by TAP '
        'MPR I/MPR/2003): [notes.json](notes.json). The original Penjelasan: [penjelasan/](penjelasan/README.md).')


def notes():
    write(os.path.join(ROOT, 'uud-1945', 'notes.json'), json.dumps(NOTES, ensure_ascii=False, indent=2) + '\n')
    r = os.path.join(ROOT, 'uud-1945', 'README.md')
    t = open(r, encoding='utf-8').read()
    if LINE not in t:
        write(r, t.rstrip('\n') + '\n\n' + LINE + '\n')


def commit(paths, author, date, msg):
    name, mail = author[:-1].split(' <')
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_AUTHOR_DATE=date,
               GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL='indonesia-law@lexifina.com')
    env.pop('GIT_COMMITTER_DATE', None)
    git = ['git', '-C', ROOT, '-c', 'user.name=Lexifina', '-c', 'user.email=indonesia-law@lexifina.com']
    subprocess.run(git + ['add', '--sparse'] + paths + ['tools/constitution/append.py'], check=True)
    subprocess.run(git + ['commit', '-q', '-m', msg], check=True, env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    n = penjelasan(a.src); print('penjelasan paragraphs', n)
    if a.commit:
        commit(['uud-1945/penjelasan'], 'UUD 1945 <uud-1945@jdih.kemenkeu.invalid>', '1970-01-01T12:00:00+0700',
               'UUD 1945: Penjelasan (Elucidation) of the original text\n\nThe Elucidation published with the 1945 '
               'Constitution, %d paragraphs, from JDIH Kementerian Keuangan; no longer part of the Constitution since '
               'the Fourth Amendment (2002).\n\nIn-force: 1945-08-18\nSource: %s\nKind: constitution\n'
               'Date-note: author date clamped to 1970-01-01; true date 1945-08-18\n' % (n, URL))
    notes()
    if a.commit:
        commit(['uud-1945/notes.json', 'uud-1945/README.md'], 'Ketetapan MPR Nomor I/MPR/2003 <tap-mpr-i-2003@mpr.invalid>',
               '2003-08-07T12:00:00+0700', 'UUD 1945: status notes (notes.json)\n\nPenjelasan repealed by Aturan Tambahan '
               'Pasal II (2002-08-10); Aturan Tambahan Pasal I spent by TAP MPR I/MPR/2003 (2003-08-07).\n\n'
               'In-force: 2003-08-07\nSource: https://peraturan.bpk.go.id/Download/86368/ketetapan-mpr-ri-nomor-i-mpr-2003-1325650924.pdf\n'
               'Kind: documentation\n')


if __name__ == '__main__':
    main()
