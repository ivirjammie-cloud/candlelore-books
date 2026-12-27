"""Build Candlelore chapter files from GITenberg / Project Gutenberg plain texts.

Same approach as tools/clean_books.py in the app repo: keep only the text
between the Gutenberg START and END markers, drop the licence, split the story
at its chapter headings and make one paragraph of every blank-line block
(hard-wrapped lines are joined). On top of that it removes illustration tags,
footnotes and their markers and transcriber notes, drops contents lists, and
joins chapters under ~200 words to the next one.

Each book only needs a small config (see books_config.py):
    chap  regex for a chapter heading line (required)
    sec   regex for a part / book / volume heading (optional; becomes "Part I · ...")
    sub   True when the line after the heading is the chapter's title
    start regex of the line where the story begins (skips title page, contents, preface)
    end   regex of the line where the story ends (drops appendices etc.)
    title function(heading, subtitle) -> chapter title (optional)

Usage: python3 build_gutenberg.py <sources dir> <output dir> slug [slug ...]
"""
import json, re, sys
from pathlib import Path

R = r'[IVXLC]+'
SMALL = {'de', 'du', 'des', 'a', 'an', 'the', 'of', 'in', 'and', 'on', 'to', 'with', 'at', 'for', 'or', 'by', 'from', 'into', 'as', 'but', 'nor', 'upon'}


def read_source(src: Path, repo: str) -> str:
    gid = repo.rsplit('_', 1)[1]
    d = src / repo
    for name in (f'{gid}-0.txt', f'{gid}.txt', f'{gid}-8.txt'):
        f = d / name
        if f.exists():
            raw = f.read_bytes()
            try:
                return raw.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    return raw.decode('cp1252')
                except UnicodeDecodeError:
                    return raw.decode('latin-1')
    raise SystemExit(f'no text file in {d}')


def body(text: str) -> str:
    text = text.replace('\ufeff', '').replace('\r\n', '\n').replace('\r', '\n')
    start = re.search(r'^\*\*\* ?START OF', text, re.M | re.I)
    end = re.search(r'^\*\*\* ?END OF', text, re.M | re.I)
    if not start:      # older files: the text starts after the "small print" licence block
        start = re.search(r'^\*END\*? ?THE SMALL PRINT.*$', text, re.M)
        if start and not end:
            end = re.compile(r'^\s*\*?End of (the )?Project Gutenberg|^\*Project Gutenberg Etext of', re.M | re.I).search(text, start.end())
    if not start or not end:
        raise SystemExit('markers not found')
    if start.group(0).startswith('***'):
        close = text.index('***', start.end())      # marker may wrap onto a second line
        out = text[text.index('\n', close) + 1:end.start()]
    else:
        out = text[start.end():end.start()]
    out = re.sub(r'\n\s*End of (the )?Project Gutenberg.*$', '', out, flags=re.I | re.S)
    lines = [l for l in out.split('\n')
             if not re.search(r'project gutenberg|gutenberg\.org|gutenberg-tm|^\s*produced by|^\s*E-?text prepared by', l, re.I)]
    return '\n'.join(lines)


def strip_notes(text: str) -> str:
    # bracketed blocks that may run over several lines
    text = re.sub(r'\[(Illustration|Ilustration|ILLUSTRATION|Footnote|FOOTNOTE|Transcriber|TRANSCRIBER|Note:|Sidenote|Decoration)[^\]]*\]', '', text, flags=re.S)
    text = re.sub(r'(?m)^(\[\d+\]|\{\d+\}) .*(?:\n(?!\s*\n).*)*', '', text)      # footnote bodies: "[3] Civil servant."
    text = re.sub(r'\[End (of )?(volume|vol\.|book|part)[^\]]*\]|\{sic\}', '', text, flags=re.S | re.I)
    text = re.sub(r'\{\d+\}|\[\d+\]|\[[a-z]\]|\[[A-Z]\](?=[\s.,;:])', '', text)
    return text


def clean_para(p: str) -> str:
    p = ' '.join(l.strip() for l in p.strip().split('\n'))
    p = re.sub(r'\s+', ' ', p).strip().replace('_', '').replace('--', '—')
    p = re.sub(r'\s+([,.;:])', r'\1', p) if re.search(r'\s[,.;:]', p) else p
    return p.strip()


cfg_drop_para = None


def paragraphs(block: str):
    out = []
    for p in re.split(r'\n\s*\n', block):
        p = clean_para(p)
        if not p or re.fullmatch(r'[\*\.\s·—-]+', p) and len(out) == 0:
            continue
        if cfg_drop_para and re.match(cfg_drop_para, p):
            continue
        if re.match(r'\[(\*+|\++|†|plate \d+|sketch omitted|Picture|Image)[\]:]?', p, re.I):
            continue      # a footnote or a picture note
        p = re.sub(r'\s?\[(\*+|\++|†)\]', '', p)
        if re.match(r'(Transcriber|TRANSCRIBER)[’\']?s? [Nn]ote|\*[A-Z]', p):
            continue
        p = re.sub(r'(?<=[\w.,;:!?’”"\'])\*+(?=[\s.,;:’”"\']|$)', '', p)
        out.append(p)
    while out and re.fullmatch(r'[\*\.\s·—―-]+|THE END\.?|FINIS\.?|The End\.?', out[-1]):
        out.pop()
    return out


def tc(t: str) -> str:
    t = t.replace('_', '').replace('--', ' — ').replace('—', ' — ')
    t = re.sub(r'\[\d+\]', '', t)
    t = re.sub(r'\s+', ' ', t).strip().rstrip('.').strip()
    letters = [c for c in t if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.75:
        t = t.upper()
    if not (t.isupper() or t.islower()):
        return t
    words = t.split(' ')
    out = []
    for n, w in enumerate(words):
        prev = words[n - 1] if n else ''
        bare = re.sub(r'[^\w]', '', w)
        if re.fullmatch(rf'{R}', bare) and bare not in ('I',) or bare == 'I' and re.fullmatch(r'(Part|Book|Chapter|Volume|PART|BOOK|CHAPTER|VOLUME)', prev):
            out.append(w)
        elif bare == 'I':
            out.append(w)
        elif n > 0 and w.lower() in SMALL and not prev.endswith(('—', ':')) and not re.fullmatch(rf'({R}|\d+)\.', prev):
            out.append(w.lower())
        else:
            lw = w.lower()
            # capitalise first letter, also after a leading quote or bracket
            out.append(re.sub(r'^([^\w]*)(\w)', lambda m: m.group(1) + m.group(2).upper(), lw))
            out[-1] = re.sub(r"^([^\w]*[A-Za-z][’'])(\w)", lambda m: m.group(1) + m.group(2).upper(), out[-1])
            out[-1] = re.sub(r"-(\w)", lambda m: '-' + m.group(1).upper(), out[-1])
    return ' '.join(out)


def find_heads(lines, rx, blank_before=True):
    rx = re.compile(rx)
    out = []
    for i, l in enumerate(lines):
        s = l.strip()
        if s and len(s) <= 100 and rx.match(s) and (not blank_before or i == 0 or not lines[i - 1].strip()):
            out.append(i)
    return out


def is_contents(paras):
    text = ' '.join(paras)
    size = len(text)
    if len(re.findall(r'\b(CHAPTER|Chapter)\b', text)) >= 3 and size < 8000:
        return True
    if len(paras) >= 6 and size / len(paras) < 45:
        return True
    return False


def words(paras):
    return sum(len(p.split()) for p in paras)


def build(text: str, cfg: dict):
    global cfg_drop_para
    cfg_drop_para = cfg.get('drop_para')
    text = strip_notes(text)
    for a, b in cfg.get('replace', []):      # fix a damaged word in the source (e.g. a lost drop capital)
        text = re.sub(a, b, text, count=1, flags=re.M)
    if cfg.get('inline'):
        text = re.sub(cfg['inline'], '', text)
    lines = text.split('\n')
    if cfg.get('drop'):
        lines = [l for l in lines if not re.match(cfg['drop'], l.strip())]
    lo, hi = 0, len(lines)
    if cfg.get('start'):
        hits = [i for i, l in enumerate(lines) if re.match(cfg['start'], l.strip())]
        if not hits or len(hits) <= cfg.get('start_n', 0):
            raise SystemExit(f'start not found: {hits}')
        lo = hits[cfg.get('start_n', 0)]
    if cfg.get('end'):
        hits = [i for i, l in enumerate(lines) if i > lo and re.match(cfg['end'], l.strip())]
        if not hits:
            raise SystemExit('end not found')
        hi = hits[0]
    toc = []
    if cfg.get('toc'):      # chapter titles that are printed only in the contents list
        a, b, entry = cfg['toc']
        ia = next(i for i, l in enumerate(lines) if re.match(a, l.strip()))
        ib = next(i for i, l in enumerate(lines) if i > ia and re.match(b, l.strip()))
        toc = [re.match(entry, l.strip()).group('t').strip() for l in lines[ia:ib] if re.match(entry, l.strip())]
    lines = lines[lo:hi]
    for a, b, repl in cfg.get('cut', []):    # replace a stretch of lines (a contents list in the middle, a wrong heading)
        ia = next(i for i, l in enumerate(lines) if re.match(a, l.strip()))
        ib = next(i for i, l in enumerate(lines) if i > ia and re.match(b, l.strip())) if b else ia + 1
        lines[ia:ib] = ['', *repl, ''] if repl else ['']
    bb = cfg.get('blank_before', True)
    chap = find_heads(lines, cfg['chap'], bb)
    sec = find_heads(lines, cfg['sec'], bb) if cfg.get('sec') else []
    sec = [i for i in sec if i not in chap]
    heads = sorted(set(chap) | set(sec))
    out, section, pending = [], cfg.get('first_sec', ''), None
    for n, i in enumerate(heads):
        j = heads[n + 1] if n + 1 < len(heads) else len(lines)
        head = lines[i].strip()
        k = i + 1 if not cfg.get('keep_head') else i
        if cfg.get('head_wrap') == 'block':      # heading block of up to 3 lines, ended by a blank line
            m = k
            while m < j and lines[m].strip() and m - k < 3:
                m += 1
            if m < j and not lines[m].strip() and len(' '.join(lines[i:m])) < 300:
                head = ' '.join(l.strip() for l in lines[i:m])
                k = m
        elif cfg.get('head_wrap'):      # heading that runs over onto the next line(s)
            while k < j and lines[k].strip() and len(lines[k].strip()) < 90 and (lines[k].strip().isupper()
                    or cfg['head_wrap'] == 'any' and (k + 1 >= j or not lines[k + 1].strip())):
                head += ' ' + lines[k].strip()
                k += 1
        subtitle = ''
        if cfg.get('sub') and i not in sec:
            while k < j and not lines[k].strip():
                k += 1
            m = k
            while m < j and lines[m].strip():
                m += 1
            nxt = ' '.join(l.strip() for l in lines[k:m])
            if nxt and len(nxt) <= cfg.get('sub_max', 120):
                subtitle = nxt
                k = m
        paras = paragraphs('\n'.join(lines[k:j]))
        if i in sec:
            section = cfg['sec_title'](head) if cfg.get('sec_title') else tc(head)
            if words(paras) < 200:
                continue
            title = section
        else:
            if toc:
                nchap = sum(1 for x in heads[:n + 1] if x not in sec)
                subtitle = toc[nchap - 1]
            if cfg.get('title'):
                title = cfg['title'](head, subtitle)
            else:
                title = tc(head) + (f' · {tc(subtitle)}' if subtitle else '')
            if section and cfg.get('prefix', True) and not (cfg.get('noprefix') and re.match(cfg['noprefix'], title)):
                title = f'{section} · {title}'
        if not paras or is_contents(paras) and words(paras) < 1500:
            continue
        if pending:
            title = pending[0] if cfg.get('keep_first_title') else f"{pending[0]} / {title.split(' · ')[-1]}" if pending[0].split(' · ')[:-1] == title.split(' · ')[:-1] else f'{pending[0]} / {title}'
            paras = pending[1] + paras
            pending = None
        if words(paras) < cfg.get('min_words', 200):
            pending = (title, paras)
            continue
        if subtitle and paras and len(paras) > 1 and re.sub(r'\W', '', paras[0]).lower() == re.sub(r'\W', '', subtitle).lower():
            paras = paras[1:]      # the chapter title printed again above the text
        # small capitals at the start of a chapter ("THE suburb of ...") -> "The suburb of ..."
        paras[0] = re.sub(r'^([“"‘\']?)([A-Z])([A-Z’\']+)(?=[\s,;—-]+[a-z])', lambda m: m.group(1) + m.group(2) + m.group(3).lower(), paras[0])
        paras[0] = re.sub(r'^([“"‘]?I) ([A-Z]{2,})(?=\s+[a-z])', lambda m: m.group(1) + ' ' + m.group(2).lower(), paras[0])
        out.append({'title': title, 'paragraphs': paras})
    if toc and len(toc) != len(chap):
        raise SystemExit(f'contents list has {len(toc)} titles, text has {len(chap)} chapters')
    if pending:
        if out:
            out[-1]['paragraphs'] += pending[1]
        else:
            out.append({'title': pending[0], 'paragraphs': pending[1]})
    seen = {}
    for c in out:
        c['title'] = cfg.get('rename', {}).get(c['title'], c['title'])
        if c['title'] in seen:      # the source repeats a chapter number
            seen[c['title']] += 1
            c['title'] = f"{c['title']} ({seen[c['title']]})"
        else:
            seen[c['title']] = 1
        c['title'] = cfg.get('rename', {}).get(c['title'], c['title'])
    if cfg.get('split'):      # a long text with no chapters of its own: parts of about this many words
        size, res = cfg['split'], []
        for c in out:
            w = words(c['paragraphs'])
            if w < size * 1.5:
                res.append(c)
                continue
            k = round(w / size)
            cur, cw, chunks = [], 0, []
            for p in c['paragraphs']:
                cur.append(p)
                cw += len(p.split())
                if cw >= w / k and len(chunks) < k - 1:
                    chunks.append(cur)
                    cur, cw = [], 0
            chunks.append(cur)
            res += [{'title': f"{c['title']} · Part {x + 1}", 'paragraphs': ps} for x, ps in enumerate(chunks)]
        out = res
    return out, '\n'.join(lines)


def check(slug, chs, region):
    """Print a short report and return a list of warnings."""
    warn = []
    total = words([p for c in chs for p in c['paragraphs']])
    raw = len(re.sub(r'\[[^\]]*\]', ' ', region).split())
    ratio = total / raw if raw else 0
    if not 0.9 <= ratio <= 1.01:
        warn.append(f'kept {ratio:.0%} of the words')
    seen = {}
    for n, c in enumerate(chs):
        for p in c['paragraphs']:
            if len(p) > 200:
                if p in seen and seen[p] != n:
                    warn.append(f'doubled paragraph in ch {seen[p]} and {n}: {p[:50]}')
                seen[p] = n
            if re.search(r'project gutenberg|\[Illustration|\[Footnote|Transcriber', p, re.I):
                warn.append(f'leftover in ch {n}: {p[:60]}')
        if words(c['paragraphs']) < 200:
            warn.append(f'short ch {n} {c["title"]}: {words(c["paragraphs"])} w')
    titles = [c['title'] for c in chs]
    if len(set(titles)) != len(titles):
        warn.append('repeated titles: ' + ', '.join(sorted({t for t in titles if titles.count(t) > 1})[:5]))
    print(f'== {slug}: {len(chs)} chapters, {total} words, kept {ratio:.1%}')
    for c in (chs[:2] + chs[-1:]) if len(chs) > 2 else chs:
        print(f'   [{c["title"]}] {c["paragraphs"][0][:70]!r} ... {c["paragraphs"][-1][-70:]!r}')
    for w in warn[:12]:
        print('   !!', w)
    return warn


def write(dst: Path, slug: str, chs):
    d = dst / slug
    if d.exists():
        for f in d.glob('*.json'):
            f.unlink()
    d.mkdir(parents=True, exist_ok=True)
    for n, c in enumerate(chs):
        (d / f'{n}.json').write_text(json.dumps(c, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def main(src, dst, slugs):
    sys.path.insert(0, str(Path(__file__).parent))
    from books_config import CONFIG
    result = {}
    for slug in slugs:
        cfg = CONFIG[slug]
        repos = cfg.get('repos') or [cfg['repo']]      # a book printed in several volumes / files
        parts = [body(read_source(Path(src), r)) for r in repos]
        for n, (rx, add) in enumerate(cfg.get('vol_start', [])):      # skip each volume's title page
            if rx:
                ls = parts[n].split('\n')
                k = next(i for i, l in enumerate(ls) if re.match(rx, l.strip()))
                parts[n] = '\n'.join(add + [''] + ls[k:])
        if cfg.get('vol_end'):
            parts = [re.split(cfg['vol_end'], t, maxsplit=1, flags=re.M)[0] for t in parts]
        text = '\n\n\n'.join(parts)
        chs, region = build(text, cfg)
        check(slug, chs, region)
        write(Path(dst), slug, chs)
        result[slug] = [c['title'] for c in chs]
    return result


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
