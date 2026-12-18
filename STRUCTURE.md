# Struktur / Structure

| Folder | Isi / What it holds |
| --- | --- |
| `uud-1945/` | Undang-Undang Dasar Negara Republik Indonesia Tahun 1945, as enacted (1945) and as amended (1999-2002) |
| `undang-undang/<tahun>/<nomor>-<judul>/` | An Undang-Undang (statute), by year and number, e.g. `undang-undang/2007/040-perseroan-terbatas/`; the Penal Code is `undang-undang/2023/001-kitab-undang-undang-hukum-pidana/`, the Criminal Procedure Code (KUHAP) `undang-undang/2025/020-kitab-undang-undang-hukum-acara-pidana/`, the Labour Law `undang-undang/2003/013-ketenagakerjaan/`. The 1981 KUHAP is in `undang-undang/1981/kuhap-1981/`, which holds only its README on main since its repeal on 2 January 2026 (its text is in the history, at `kuhap-1981/` in commits before 17 December 2026; `data/paths.json` gives the old name and the folder, in the form the shared publisher reads) |
| `undang-undang-darurat/<tahun>/<nomor>-<judul>/` | An Undang-Undang Darurat (emergency statute, 1950-1959), filed as enacted |
| `peraturan-pemerintah-pengganti-undang-undang/<tahun>/<nomor>-<judul>/` | A Perpu (government regulation in lieu of a statute) |
| `peraturan-pemerintah/<tahun>/<nomor>-<judul>/` | A Peraturan Pemerintah (government regulation) |
| `peraturan-presiden/<tahun>/<nomor>-<judul>/` | A Peraturan Presiden (presidential regulation) |

Each folder holds one file per article: `pasal-079.md` is Pasal 79; an amending law whose articles are numbered in
Roman figures has `pasal-i.md`, `pasal-ii.md` (Pasal I holds the amendments it makes, as printed). `pembukaan.md` is
the preamble (Menimbang, Mengingat, Memutuskan), `penutup.md` the closing (signature and promulgation), and
`README.md` lists the files with the law's dates and source. No folder holds more than 1,000 entries. An amending law
is filed as enacted under its own number; the text of the law it amends is not changed by it.

## Tanggal / Dates

Each version is one commit, dated 12:00 Asia/Jakarta on the day it took effect, which its `In-force:` trailer
repeats; `In-force-basis:` says where that day comes from:

- `promulgation-day`: the law says it takes effect on the day it is promulgated ("mulai berlaku pada tanggal
  diundangkan"), and that day is printed in its closing ("Diundangkan di Jakarta pada tanggal ...");
- `promulgation-day-database`: the same, where the PDF prints no promulgation day and the JDIH Setneg record gives it;
- `commencement-clause-date`: the commencement clause names the day;
- `promulgation-plus-<n>-<tahun|bulan|hari>`: the clause fixes a period after promulgation (the Penal Code: three
  years, so 2 January 2026);
- `signing-day`: the clause says the day it was signed (ditetapkan);
- `promulgation-day-front-matter`: as `promulgation-day`, where the text prints no promulgation day and the LawCodex copy's front matter (from the JDIH BPK record) gives it.

Instruments imported from the LawCodex copy (https://github.com/LawCodex/id) are dated only where the front-matter in-force day equals the day the text's own commencement clause gives; the commit's `Source-copy:` trailer names the file and revision.

A law whose commencement is retroactive, split or left to a later act, a scan with no text layer, or a text whose
numbering does not parse, is held out. Versions before 1970 are dated 1 January 1970 (git cannot store earlier
dates), with the real day in the `In-force:` trailer. No date in this repository is the day we downloaded anything.
Commits whose text comes from a publisher's OCR layer carry `Text-source: publisher OCR`.
