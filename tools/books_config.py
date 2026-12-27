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

KIY = ['THE REPAIRER OF REPUTATIONS', 'THE MASK', 'IN THE COURT OF THE DRAGON', 'THE YELLOW SIGN', "THE DEMOISELLE D'YS",
       "THE PROPHETS' PARADISE", 'THE STREET OF THE FOUR WINDS', 'THE STREET OF THE FIRST SHELL',
       'THE STREET OF OUR LADY OF THE FIELDS', 'RUE BARREE']
DG = ["DRACULA'S GUEST", "THE JUDGE'S HOUSE", 'THE SQUAW', 'THE SECRET OF THE GROWING GOLD', 'THE GIPSY PROPHECY',
      'THE COMING OF ABEL BEHENNA', 'THE BURIAL OF THE RATS', 'A DREAM OF RED HANDS', 'CROOKEN SANDS']
HLB = ['The Adventure of Wisteria Lodge', 'The Adventure of the Cardboard Box', 'The Adventure of the Red Circle',
       'The Adventure of the Bruce-Partington Plans', 'The Adventure of the Dying Detective',
       'The Disappearance of Lady Frances Carfax', "The Adventure of the Devil's Foot", 'His Last Bow']


def one_of(names):
    return '^(' + '|'.join(re.escape(n) for n in names) + r')\.?$'


CONFIG.update({
    # ---------- Step B ----------
    'valley-of-fear': dict(repo='The-Valley-of-Fear_3289', start=r'^Part 1--', end=None,
        sec=r'^Part \d--.+$', chap=r'^(Chapter \d+--.+|Epilogue)$',
        sec_title=lambda h: re.sub(r'^Part (\d)--(.+)$', r'Part \1', h), noprefix=r'^Epilogue$',
        title=lambda h, s: h if h == 'Epilogue' else re.sub(r'^Chapter (\d+)--(.+)$', r'Chapter \1 · \2', h)),
    'his-last-bow': dict(repos=['The-Adventure-of-Wisteria-Lodge_2343', 'The-Adventure-of-the-Cardboard-Box_2344',
        'The-Adventure-of-the-Red-Circle_2345', 'The-Adventure-of-the-Bruce-Partington-Plans_2346',
        'The-Adventure-of-the-Dying-Detective_2347', 'The-Disappearance-of-Lady-Frances-Carfax_2348',
        'The-Adventure-of-the-Devil-s-Foot_2349', 'His-Last-Bow--An-Epilogue-of-Sherlock-Holmes_2350'],
        chap=one_of(HLB), drop=r'^(by|By|Sir Arthur Conan Doyle|CONTENTS|1\. The Singular Experience of Mr\. John Scott Eccles|2\. The Tiger of San Pedro)$',
        drop_para=r'^(\(Part of a collection|An Epilogue of Sherlock Holmes$)', title=lambda h, s: h, prefix=False,
        sub_heads=r'^\d\.  .+$'),
    'man-who-was-thursday': dict(repo='The-Man-Who-Was-Thursday--A-Nightmare_1695', start=r'^CHAPTER I\. ',
        chap=rf'^CHAPTER {R}\. .+$', title=chapter_with_title(rf'^CHAPTER (?P<n>{R})\. (?P<t>.+)$')),
    'king-in-yellow': dict(repo='The-King-in-Yellow_8492', start=r'^THE REPAIRER OF REPUTATIONS$', chap='^(' + '|'.join(re.escape(n) for n in KIY) + ')$',
        title=lambda h, s: {'RUE BARREE': 'Rue Barrée', "THE DEMOISELLE D'YS": "The Demoiselle d'Ys"}.get(h.rstrip('.'), title_case(h))),
    'jewel-of-seven-stars': dict(repo='The-Jewel-of-Seven-Stars_3781', start=r'^Chapter I$', chap=rf'^Chapter {R}$', sub=True),
    'lair-of-the-white-worm': dict(repo='The-Lair-of-the-White-Worm_1188', start=r'^CHAPTER I--',
        chap=rf'^CHAPTER {R}--.+$', title=chapter_with_title(rf'^CHAPTER (?P<n>{R})--(?P<t>.+)$')),
    'draculas-guest': dict(repo='Dracula-s-Guest_10150', start=r"^Dracula's Guest$", chap=one_of([title_case(t).replace("'S", "'s") for t in DG] + ["Dracula's Guest", "The Judge's House"]), title=lambda h, s: h,
        drop=r'^[|+]'),
    'scarlet-letter': dict(repo='The-Scarlet-Letter_25344', start=r'^THE CUSTOM-HOUSE\.$', start_n=1, end=r"^TRANSCRIBER'S NOTES$", drop_para=r'^(THE SCARLET LETTER\.|Cambridge: Electrotyped.*)$',
        chap=rf'^(THE CUSTOM-HOUSE\.|{R}\.)$', sub=True,
        title=lambda h, s: 'The Custom-House · Introductory' if h.startswith('THE CUSTOM') else f'Chapter {h.rstrip(".")} · {title_case(s)}'),
    'house-of-the-seven-gables': dict(repo='The-House-of-the-Seven-Gables_77', start=r'^I\s+The Old Pyncheon Family$',
        chap=rf'^{R}\s+\S.+$', title=lambda h, s: re.sub(rf'^({R})\s+(.+)$', r'Chapter \1 · \2', h)),
    'david-copperfield': dict(repo='David-Copperfield_766', start=r'^CHAPTER 1\. I AM BORN$', start_n=0,
        chap=r'^CHAPTER \d+\. .+$', head_wrap=True, title=chapter_with_title(r'^CHAPTER (?P<n>\d+)\. (?P<t>.+)$')),
})

JSS = ['HOW THE WHALE GOT HIS THROAT', 'HOW THE CAMEL GOT HIS HUMP', 'HOW THE RHINOCEROS GOT HIS SKIN', 'HOW THE LEOPARD GOT HIS SPOTS',
       'THE ELEPHANT’S CHILD', 'THE SING-SONG OF OLD MAN KANGAROO', 'THE BEGINNING OF THE ARMADILLOS', 'HOW THE FIRST LETTER WAS WRITTEN',
       'HOW THE ALPHABET WAS MADE', 'THE CRAB THAT PLAYED WITH THE SEA', 'THE CAT THAT WALKED BY HIMSELF', 'THE BUTTERFLY THAT STAMPED']
NUMW = {'ONE': '1', 'TWO': '2', 'THREE': '3', 'FOUR': '4', 'FIVE': '5', 'SIX': '6'}

CONFIG.update({
    # ---------- Step C ----------
    'silas-marner': dict(repo='Silas-Marner_550', start=r'^PART ONE$', sec=r'^PART (ONE|TWO)$', chap=rf'^(CHAPTER {R}|CONCLUSION\.?)$',
        noprefix=r'^Conclusion$', sec_title=lambda h: title_case(h)),
    'mill-on-the-floss': dict(repo='The-Mill-on-the-Floss_6688', start=r'^Book I$', sec=rf'^Book {R}$', chap=rf'^Chapter {R}$', sub=True,
        sec_title=lambda h: h),
    'return-of-the-native': dict(repo='The-Return-of-the-Native_122', start=r'^BOOK ONE -- ', sec=r'^BOOK [A-Z]+ -- .+$',
        chap=r'^\d+--.+$', head_wrap='any', inline=r'(?<=\S)\(1\)|(?<=,)\s\(1\)', drop_para=r'^\(1\) ', sec_title=lambda h: 'Book ' + NUMW[h.split()[1]],
        title=lambda h, s: re.sub(r'^(\d+)--(.+)$', lambda m: f'Chapter {m.group(1)} · {title_case(m.group(2))}', h)),
    'notes-from-underground': dict(repo='Notes-from-the-Underground_600', start=r'^PART I$', sec=r'^PART I+$', chap=rf'^{R}$',
        sec_title=lambda h: {'PART I': 'Part I · Underground', 'PART II': 'Part II · À Propos of the Wet Snow'}[h],
        title=lambda h, s: h, drop=r'^(Underground|A Propos of the Wet Snow)$'),
    'five-children-and-it': dict(repo='Five-Children-and-It_778', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$',
        toc=(r'^CONTENTS$', r'^CHAPTER 1$', r'^\d+\.\s+(?P<t>.+)$')),
    'heidi': dict(repo='Heidi_1448', start=rf'^CHAPTER I\. ', chap=rf'^CHAPTER {R}\.\s+.+$',
        title=chapter_with_title(rf'^CHAPTER (?P<n>{R})\.\s+(?P<t>.+)$')),
    'pollyanna': dict(repo='Pollyanna_1450', start=r'^CHAPTER I\. MISS POLLY$', chap=rf'^CHAPTER {R}\. .+$',
        title=chapter_with_title(rf'^CHAPTER (?P<n>{R})\. (?P<t>.+)$')),
    'rebecca-of-sunnybrook-farm': dict(repo='Rebecca-of-Sunnybrook-Farm_498', start=r'^REBECCA OF SUNNYBROOK FARM$', start_n=-1,
        chap=rf'^{R}$', sub=True, title=lambda h, s: f'Chapter {h} · {title_case(s)}'),
    'princess-and-the-goblin': dict(repo='The-Princess-and-the-Goblin_708', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$',
        toc=(r'^CONTENTS$', r'^CHAPTER 1$', r'^\d+\.\s+(?P<t>.+)$')),
    'just-so-stories': dict(repo='Just-So-Stories_2781', start=r'^HOW THE WHALE GOT HIS THROAT$', start_n=1,
        chap='^(' + '|'.join(re.escape(n) for n in JSS) + ')$', title=story),
})
