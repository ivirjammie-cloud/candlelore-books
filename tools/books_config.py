"""Per-book settings for build_gutenberg.py (only the chapter-heading pattern and a few extras)."""
import re

R = r'[IVXLC]+'
ORD = r'(FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|ELEVENTH|TWELFTH)'
SMALL = {'a', 'an', 'the', 'of', 'in', 'and', 'on', 'to', 'with', 'at', 'for', 'or', 'by', 'from', 'into', 'as', 'but', 'upon'}


def title_case(t):
    from build_gutenberg import tc
    return tc(t)


def chapter_with_title(rx, word='Chapter'):
    """heading like 'CHAPTER IV. THE TITLE' or '4 THE TITLE' -> 'Chapter IV · The Title'"""
    def f(head, sub):
        m = re.match(rx, head)
        num, rest = m.group('n'), (m.groupdict().get('t') or '').strip(' .—-:')
        rest = rest or sub
        return f'{word} {num}' + (f' · {title_case(rest)}' if rest else '')
    return f


def plain(head, sub):
    return title_case(head) + (f' · {title_case(sub)}' if sub else '')


def story(head, sub):
    return title_case(head)


CONFIG = {
    # ---------- Step A ----------
    'northanger-abbey': dict(repo='Northanger-Abbey_121', start=r'^CHAPTER 1$', end=r'^A NOTE ON THE TEXT$', chap=r'^CHAPTER \d+$'),
    'mansfield-park': dict(repo='Mansfield-Park_141', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$'),
    'phantom-of-the-opera': dict(repo='The-Phantom-of-the-Opera_175', start=r'^Prologue$', drop_para=r'^IN WHICH THE AUTHOR OF THIS SINGULAR', end=r'^THE END$',
        chap=rf'^(Prologue|Chapter {R}\s+.+|Epilogue\.?)$',
        title=lambda h, s: 'Prologue' if h == 'Prologue' else 'Epilogue' if h.startswith('Epilogue')
            else re.sub(rf'^Chapter ({R})\s+(.+)$', lambda m: f'Chapter {m.group(1)} · {m.group(2).strip()}', h)),
    'twenty-thousand-leagues': dict(repo='Twenty-Thousand-Leagues-under-the-Sea_164', start=r'^PART ONE$',
        sec=r'^PART (ONE|TWO)$', chap=rf'^CHAPTER {R}$', sub=True),
    'journey-to-the-centre-of-the-earth': dict(repo='A-Journey-to-the-Centre-of-the-Earth_18857', start=r'^CHAPTER 1$', end=r'^End of the Voyage Extraordinaire',
        chap=r'^CHAPTER \d+$', sub=True),
    'three-musketeers': dict(repo='The-Three-Musketeers_1257', start=r'^1 THE THREE PRESENTS', start_n=1, blank_before=False, head_wrap=True,
        chap=r'^\d{1,2} [A-Z’\'][A-Z0-9’\'.,:;* -]+$|^EPILOGUE$', sub=False,
        title=lambda h, s: 'Epilogue' if h == 'EPILOGUE' else chapter_with_title(r'^(?P<n>\d+) (?P<t>.+)$')(h.replace('*', ''), '')),
    'peter-pan': dict(repo='Peter-Pan_16', inline=r'\s?\[[^\]\n]{1,60}(\n[^\]\n]{1,60})?\]', start=r'^Chapter 1 PETER', start_n=1,
        chap=r'^Chapter \d+ .+$', title=chapter_with_title(r'^Chapter (?P<n>\d+) (?P<t>.+)$')),
    'heart-of-darkness': dict(repo='Heart-of-Darkness_219', chap=rf'^{R}$', title=lambda h, s: f'Part {h}'),
    'hunchback-of-notre-dame': dict(repo='Notre-Dame-De-Paris_2610', start=r'^BOOK FIRST\.$', start_n=1, drop=r'^(\d+|VOLUME [IV]+\.?)$',
        cut=[(r'^TABLE OF CONTENTS\.$', r'^CHAPTER I\. THE DANGER OF CONFIDING', ['BOOK SEVENTH.'])], head_wrap=True,
        sec=rf'^BOOK {ORD}\.$', chap=rf'^CHAPTER {R}\. .+$',
        sec_title=lambda h: 'Book ' + h.split()[1].rstrip('.').capitalize(),
        title=chapter_with_title(rf'^CHAPTER (?P<n>{R})\. (?P<t>.+)$')),
    'return-of-sherlock-holmes': dict(repo='The-Return-of-Sherlock-Holmes_108', start=r'^THE ADVENTURE OF THE EMPTY HOUSE$',
        drop=r'^GRAPHIC\b', chap=r'^THE ADVENTURE OF (THE )?[A-Z. ’\'-]+$', title=story),
}
