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

GLASS = r'^(GREEN TEA|THE FAMILIAR|MR\. JUSTICE HARBOTTLE|THE ROOM IN THE DRAGON VOLANT|CARMILLA)\.$'
GSA = ["CANON ALBERIC'S SCRAP-BOOK", 'LOST HEARTS', 'THE MEZZOTINT', 'THE ASH-TREE', 'NUMBER 13', 'COUNT MAGNUS',
       "'OH, WHISTLE, AND I'LL COME TO YOU, MY LAD'", 'THE TREASURE OF ABBOT THOMAS']

CONFIG.update({
    # ---------- Step D ----------
    'the-monk': dict(repo='The-Monk--A-Romance_601', start=r'^VOLUME I$', sec=rf'^VOLUME {R}$', chap=rf'^CHAPTER {R}$',
        sec_title=lambda h: title_case(h)),
    'melmoth-the-wanderer': dict(repos=['Melmoth-the-Wanderer-Vol-1-of-4_53685', 'Melmoth-the-Wanderer-Vol-2-of-4_53686',
        'Melmoth-the-Wanderer-Vol-3-of-4_53687', 'Melmoth-the-Wanderer-Vol-4-of-4_53688'],
        vol_start=[(r'^CHAPTER [IVXL]+\.$', [])] * 4, drop_para=r'^\[Music\]$', vol_end=r'^\s*END OF (THE )?(VOLUME )?[A-Z]+( VOLUME)?\.|^\s*THE END\.?\s*$|^\s*FINIS\.',
        chap=rf'^CHAPTER {R}\.$', title=lambda h, s: 'Chapter ' + h.split()[1].rstrip('.')),
    'vathek': dict(repo='VathekAn-Arabian-Tale_42401', start=r'^VATHEK\.$', end=r'^NOTES\.$', chap=r'^VATHEK\.$', inline=r'\s?\{\d+[a-z]?\}',
        title=lambda h, s: 'Vathek', split=6000),
    'ghost-stories-of-an-antiquary': dict(repo='Ghost-Stories-of-an-Antiquary_8486', start=r"^CANON ALBERIC'S SCRAP-BOOK$",
        chap='^(' + '|'.join(re.escape(n) for n in GSA) + ')$', title=lambda h, s: {'NUMBER 13': 'Number 13',
            "'OH, WHISTLE, AND I'LL COME TO YOU, MY LAD'": '“Oh, Whistle, and I’ll Come to You, My Lad”'}.get(h, title_case(h))),
    'in-a-glass-darkly': dict(repos=['In-a-Glass-Darkly-v.-1-3_37172', 'In-a-Glass-Darkly-v.-2-3_37173', 'In-a-Glass-Darkly-v.-3-3_37174'],
        vol_start=[(r'^GREEN TEA\.$', []), (r'^PROLOGUE\.$', ['THE ROOM IN THE DRAGON VOLANT.']), (r'^CHAPTER [IVXL]+\.$', [])],
        vol_end=r'^\s*END OF THE [A-Z]+ VOLUME', sec=GLASS, chap=rf'^(CHAPTER {R}\.|PROLOGUE\.|CONCLUSION\.)$', sub=True,
        sec_title=lambda h: {'MR. JUSTICE HARBOTTLE.': 'Mr. Justice Harbottle'}.get(h, title_case(h)),
        title=lambda h, s: (title_case(h) if not h.startswith('CHAPTER') else f'Chapter {h.split()[1].rstrip(".")}') + (f' · {title_case(s)}' if s else '')),
    'haunted-hotel': dict(repo='The-Haunted-Hotel--A-Mystery-of-Modern-Venice_170', start=r'^THE FIRST PART$',
        sec=r'^THE [A-Z]+ PART$', chap=rf'^(CHAPTER {R}|POSTSCRIPT)$', noprefix=r'^Postscript$', sec_title=lambda h: title_case(h)),
    'lady-of-the-shroud': dict(repo='The-Lady-of-the-Shroud_3095', start=r'^BOOK I: ', chap=rf'^BOOK {R}: .+$',
        title=lambda h, s: re.sub(rf'^BOOK ({R}): (.+)$', lambda m: f'Book {m.group(1)} · {title_case(m.group(2))}', h)),
    'mystery-of-edwin-drood': dict(repo='The-Mystery-of-Edwin-Drood_564', start=r'^CHAPTER I—THE DAWN$',
        chap=rf'^(CHAPTER {R}—.+|HOW MR\. SAPSEA CEASED TO BE A MEMBER OF THE EIGHT CLUB)$',
        title=lambda h, s: 'Fragment · How Mr. Sapsea Ceased to Be a Member of the Eight Club' if h.startswith('HOW') else
            chapter_with_title(rf'^CHAPTER (?P<n>{R})—(?P<t>.+)$')(h, s)),
    'lady-audleys-secret': dict(repo='Lady-Audley-s-Secret_8954', start=r'^CHAPTER I\.?$', end=r'^THE END\.$', chap=rf'^CHAPTER {R}\.?$', sub=True,
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")}' + (f' · {title_case(s)}' if s else '')),
    'riddle-of-the-sands': dict(repo='The-Riddle-of-the-Sands_2360', start=r'^I\. The Letter$', chap=rf'^({R}\. .+|BY THE EDITOR)$', drop_para=r'^\[For this chapter see',
        title=lambda h, s: 'Epilogue · By the Editor' if h == 'BY THE EDITOR' else re.sub(rf'^({R})\. (.+)$', r'Chapter \1 · \2', h)),
})


def roman_title(word='CHAPTER', sep=r'\.?\s+'):
    """'CHAPTER IV. THE TITLE' -> 'Chapter IV · The Title' (any separator)"""
    rx = rf'^{word}\s+(?P<n>{R}|\d+)(?:{sep}(?P<t>.+))?$'
    return chapter_with_title(rx)


CONFIG.update({
    # ---------- Step E ----------
    'captain-blood': dict(repo='Captain-Blood_1965', start=r'^CHAPTER I\. THE MESSENGER$', chap=rf'^CHAPTER {R}\. .+$',
        title=roman_title(sep=r'\.\s+')),
    'scaramouche': dict(repo='Scaramouche--A-Romance-of-the-French-Revolution_1947', start=r'^BOOK I: THE ROBE$',
        sec=rf'^BOOK {R}: .+$', chap=rf'^CHAPTER {R}\. .+$', title=roman_title(sep=r'\.\s+'),
        sec_title=lambda h: re.sub(rf'^BOOK ({R}): (.+)$', lambda m: f'Book {m.group(1)}', h)),
    'sea-wolf': dict(repo='The-Sea-Wolf_1074', start=r'^CHAPTER I$', end=r'^THE END$', chap=rf'^CHAPTER {R}$'),
    'kim': dict(repo='Kim_2226', inline=r'\s?\[[^\]\n]{1,80}(\n[^\]\n]{1,80})?\]', start=r'^Chapter 1$', chap=r'^Chapter \d+$'),
    'captains-courageous': dict(repo='-Captains-Courageous---A-Story-of-the-Grand-Banks_2186', start=r'^CHAPTER I$', chap=rf'^CHAPTER\s+{R}$',
        title=lambda h, s: 'Chapter ' + h.split()[-1]),
    'she': dict(repo='She_3155', start=r'^INTRODUCTION$', chap=rf'^({R}|INTRODUCTION)$', sub=True,
        title=lambda h, s: 'Introduction' if h == 'INTRODUCTION' else f'Chapter {h} · {title_case(s)}'),
    'allan-quatermain': dict(repo='Allan-Quatermain_711', start=r'^INTRODUCTION$', start_n=1, end=r'^AUTHORITIES$',
        chap=rf'^(INTRODUCTION|CHAPTER {R}\s+.+)$',
        title=lambda h, s: 'Introduction' if h == 'INTRODUCTION' else roman_title(sep=r'\s+')(h, s)),
    'black-arrow': dict(repo='The-Black-Arrow--A-Tale-of-Two-Roses_848', start=r'^PROLOGUE--', sec=rf'^BOOK {R}--.+$',
        chap=rf'^(PROLOGUE|CHAPTER {R})--.+$', noprefix=r'^Prologue',
        sec_title=lambda h: re.sub(rf'^BOOK ({R})--.+$', r'Book \1', h),
        title=lambda h, s: re.sub(r'^PROLOGUE--(.+)$', lambda m: f'Prologue · {title_case(m.group(1))}', h) if h.startswith('PROLOGUE')
            else roman_title(sep='--')(h, s)),
    'master-of-ballantrae': dict(repo='The-Master-of-Ballantrae--A-Winter-s-Tale_864', start=r'^CHAPTER I\.', end=r'^Footnotes\.$', head_wrap='any', chap=rf'^CHAPTER {R}\.(—|\s).+$',
        title=lambda h, s: roman_title(sep=r'\.(?:—|\s+)')(re.sub(r'\s*\(_?continued_?\)', '', h), s) + (' (continued)' if 'continued' in h else '')),
    'coral-island': dict(repo='The-Coral-Island-A-Tale-of-the-Pacific-Ocean_646', start=r'^CHAPTER I\.$', chap=rf'^CHAPTER {R}\.$',
        title=lambda h, s: 'Chapter ' + h.split()[1].rstrip('.')),
})

ORDW = {'FIRST': 'I', 'SECOND': 'II', 'THIRD': 'III'}

CONFIG.update({
    # ---------- Step F ----------
    'swiss-family-robinson': dict(repo='The-Swiss-Family-Robinson--or-Adventures-in-a-Desert-Island_11703', start=r'^CHAPTER I\.$', end=r'^CHRISTMAS$',
        drop_para=r'^END OF THE FIRST PART OF THE JOURNAL\.$', chap=rf'^(CHAPTER {R}\.?|POSTSCRIPT BY THE EDITOR\.|CONCLUSION\.|POSTSCRIPT TWO YEARS AFTER\.)$', drop=r'^CONTINUATION OF THE JOURNAL\.$',
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")}' if h.startswith('CHAPTER') else title_case(h)),
    'mysterious-island': dict(repo='The-Mysterious-Island_1268', start=r'^PART 1--', sec=r'^PART \d(--.+)?$', chap=r'^Chapter \d+$',
        sec_title=lambda h: 'Part ' + h.split()[1][0]),
    'from-the-earth-to-the-moon': dict(repo='From-the-Earth-to-the-Moon--and-Round-the-Moon_83', start=r'^CHAPTER I$', end=r'^ROUND THE MOON$',
        chap=rf'^CHAPTER {R}$', sub=True),
    'bleak-house': dict(repo='Bleak-House_1023', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$', sub=True),
    'hard-times': dict(repo='Hard-Times_786', start=r'^BOOK THE FIRST$', start_n=-1, end=r'^FOOTNOTES$', sec=r'^BOOK THE [A-Z]+$', drop_para=r'^END OF THE [A-Z]+ BOOK$',
        chap=rf'^CHAPTER {R}$', sub=True, sec_title=lambda h: 'Book ' + ORDW[h.split()[2]]),
    'nicholas-nickleby': dict(repo='Nicholas-Nickleby_967', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$', sub=True, sub_max=500),
    'pickwick-papers': dict(repo='The-Pickwick-Papers_580', start=r'^CHAPTER I\. THE PICKWICKIANS$', start_n=-1, head_wrap=True,
        chap=rf'^CHAPTER {R}\. .+$', title=roman_title(sep=r'\.\s+')),
    'vanity-fair': dict(repo='Vanity-Fair_599', start=r'^BEFORE THE CURTAIN$', chap=rf'^(CHAPTER {R}|BEFORE THE CURTAIN)$', sub=True,
        title=lambda h, s: 'Before the Curtain' if h.startswith('BEFORE') else f'Chapter {h.split()[1]} · {s}'),
    'barchester-towers': dict(repo='Barchester-Towers_3409', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$', sub=True),
    'cranford': dict(repo='Cranford_394', start=r'^CHAPTER I—OUR SOCIETY$', start_n=-1, end=r'^PRINTED BY', chap=rf'^CHAPTER {R}—.+$',
        title=roman_title(sep='—')),
})

PARTW = {'First': 'I', 'Second': 'II', 'Third': 'III', 'Fourth': 'IV', 'Fifth': 'V', 'Sixth': 'VI'}

CONFIG.update({
    # ---------- Step G ----------
    'wives-and-daughters': dict(repo='Wives-and-Daughters_4274', start=r'^CHAPTER I\.$', chap=rf'^CHAPTER {R}\.$', sub=True,
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")} · {title_case(s)}'),
    'agnes-grey': dict(repo='Agnes-Grey_767', drop_para=r'^Spottiswode & Co', start=r'^CHAPTER I—THE PARSONAGE$', chap=rf'^CHAPTER {R}—.+$', title=roman_title(sep='—')),
    'tenant-of-wildfell-hall': dict(repo='The-Tenant-of-Wildfell-Hall_969', start=r'^CHAPTER I$', end=r'^THE END$', chap=rf'^CHAPTER {R}$'),
    'villette': dict(repo='Villette_9182', start=r'^CHAPTER I\.$', end=r'^THE END\.$', chap=rf'^CHAPTER {R}\.?$', sub=True,
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")} · {title_case(s)}'),
    'jude-the-obscure': dict(repo='Jude-the-Obscure_153', start=r'^Part First$', start_n=-1, sec=r'^Part (First|Second|Third|Fourth|Fifth|Sixth)$',
        chap=rf'^{R}$', sec_title=lambda h: f'Part {PARTW[h.split()[1]]}', title=lambda h, s: 'Chapter ' + h, drop=r'^AT [A-Z ]+$'),
    'mayor-of-casterbridge': dict(repo='The-Mayor-of-Casterbridge_143', start=r'^1\.$', chap=r'^\d+\.$', title=lambda h, s: 'Chapter ' + h.rstrip('.')),
    'washington-square': dict(repo='Washington-Square_2870', start=r'^I$', chap=rf'^{R}$', title=lambda h, s: 'Chapter ' + h),
    'portrait-of-a-lady': dict(repos=['The-Portrait-of-a-Lady---Volume-1_2833', 'The-Portrait-of-a-Lady---Volume-2_2834'],
        vol_start=[(r'^CHAPTER I$', []), (r'^CHAPTER XXVIII$', [])], chap=rf'^CHAPTER {R}$'),
    'the-awakening': dict(repo='The-Awakening-and-Selected-Short-Stories_160', start=r'^THE AWAKENING$', start_n=1, end=r'^BEYOND THE BAYOU$',
        chap=rf'^{R}$', title=lambda h, s: 'Chapter ' + h),
    'house-of-mirth': dict(repo='The-House-of-Mirth_284', start=r'^BOOK ONE$', end=r'^THE END$', sec=r'^BOOK (ONE|TWO)$', chap=r'^Chapter \d+$',
        sec_title=lambda h: title_case(h)),
})

PARTN = {'ONE': 'I', 'TWO': 'II', 'THREE': 'III', 'FOUR': 'IV', 'FIVE': 'V', 'SIX': 'VI', 'SEVEN': 'VII'}

CONFIG.update({
    # ---------- Step H ----------
    'my-antonia': dict(repo='My--ntonia_19810', start=r'^INTRODUCTION$', start_n=-1, end=r'^FOOTNOTES$', inline=r'\(\d\)',
        sec=r'^BOOK [IV]+\s?—\s?.+$', chap=rf'^({R}|INTRODUCTION)$', noprefix=r'^Introduction$',
        sec_title=lambda h: re.sub(r'^BOOK ([IV]+)\s?—\s?(.+)$', lambda m: f'Book {m.group(1)} · {title_case(m.group(2))}', h),
        title=lambda h, s: 'Introduction' if h == 'INTRODUCTION' else 'Chapter ' + h),
    'o-pioneers': dict(repo='O-Pioneers-_24', start=r'^PART I\. ', sec=r'^PART [IV]+\. .+$', chap=rf'^{R}$',
        sec_title=lambda h: re.sub(r'^PART ([IV]+)\. (.+)$', r'Part \1 · \2', h), title=lambda h, s: 'Chapter ' + h),
    'red-badge-of-courage': dict(repo='The-Red-Badge-of-Courage_73', start=r'^Chapter 1$', end=r'^THE END\.$', chap=r'^Chapter \d+$'),
    'lord-jim': dict(repo='Lord-Jim_5658', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$', title=lambda h, s: 'Chapter ' + h.split()[1]),
    'secret-agent': dict(repo='The-Secret-Agent--A-Simple-Tale_974', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$'),
    'dead-souls': dict(repo='Dead-Souls_1081', start=r'^PART I$', end=r'^FOOTNOTES:$', sec=r'^PART I+$', chap=rf'^CHAPTER {R}$',
        sec_title=lambda h: title_case(h)),
    'resurrection': dict(repo='Resurrection_1938', start=r'^CHAPTER I\.$', sec=r'^BOOK [IV]+\.$', chap=rf'^CHAPTER {R}\.$', sub=True,
        sec_title=lambda h: title_case(h.rstrip('.')), first_sec='Book I',
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")}' + (f' · {title_case(s)}' if s else '')),
    'candide': dict(repo='Candide_19942', start=r'^I$', start_n=0, end=r'^FOOTNOTES:$', chap=rf'^{R}$', sub=True, sub_max=300,
        title=lambda h, s: f'Chapter {h} · {title_case(s)}'),
    'sorrows-of-young-werther': dict(repo='The-Sorrows-of-Young-Werther_2527', start=r'^PREFACE$', chap=r'^(PREFACE|BOOK II?\.?|THE EDITOR TO THE READER\.)$',
        title=lambda h, s: title_case(h.rstrip('.')), rename={'Preface / Book I': 'Book I'}),
    'germinal': dict(repo='Germinal_56528', start=r'^PART ONE$', sec=r'^PART [A-Z]+$', chap=rf'^CHAPTER {R}$',
        sec_title=lambda h: 'Part ' + PARTN[h.split()[1]]),
})


def ninety_three_sec():
    state = {'part': ''}

    def f(h):
        m = re.match(r'^PART ([IV]+)\.', h)
        if m:
            state['part'] = m.group(1)
            return f'Part {state["part"]}'
        return f'Part {state["part"]} · Book {h.split()[1].rstrip(".")}'
    return f


FOODW = {'FIRST': '1', 'SECOND': '2', 'THIRD': '3', 'FOURTH': '4', 'FIFTH': '5'}

CONFIG.update({
    # ---------- Step I ----------
    'twenty-years-after': dict(repo='Twenty-Years-After_1259', start=r'^1\. The Shade of Cardinal Richelieu\.$', start_n=1, head_wrap='block',
        chap=r'^\d{1,2}\. [A-Z’\'].+$', title=lambda h, s: re.sub(r'^(\d+)\. (.+?)\.?$', r'Chapter \1 · \2', h)),
    'man-in-the-iron-mask': dict(repo='The-Man-in-the-Iron-Mask_2759', start=r'^Chapter I\. The Prisoner\.$', head_wrap='block', end=r'^Footnotes$', drop_para=r'^End of The Man in the Iron Mask',
        chap=rf'^Chapter {R}[.:] .+$', title=lambda h, s: re.sub(rf'^Chapter ({R})[.:] (.+?)\.?$', r'Chapter \1 · \2', h)),
    'pere-goriot': dict(repo='Father-Goriot_1237', start=r'^FATHER GORIOT$', start_n=1, end=r'^ADDENDUM$', chap=r'^FATHER GORIOT$',
        title=lambda h, s: 'Père Goriot', split=7000),
    'eugenie-grandet': dict(repo='Eugenie-Grandet_1715', start=r'^EUGENIE GRANDET$', start_n=1, end=r'^ADDENDUM$', chap=rf'^{R}$',
        title=lambda h, s: 'Chapter ' + h),
    'ninety-three': dict(repo='Ninety-Three_49372', start=r'^PART I\.$', end=r'^THE END\.$', sec=r'^(PART [IV]+\.|BOOK [IVX]+\.)$',
        chap=rf'^{R}\.$', sub=True, sec_title=ninety_three_sec(),
        title=lambda h, s: f'Chapter {h.rstrip(".")}' + (f' · {title_case(s)}' if s else '')),
    'first-men-in-the-moon': dict(repo='The-First-Men-in-the-Moon_1013', start=r'^Chapter 1$', chap=r'^Chapter \d+$', sub=True),
    'food-of-the-gods': dict(repo='The-Food-of-the-Gods-and-How-It-Came-to-Earth_11696', start=r'^BOOK I\.$', start_n=1, end=r'^THE END\.$',
        sec=r'^BOOK [IV]+\.?$', chap=r'^CHAPTER THE [A-Z]+\.?$', sub=True,
        sec_title=lambda h: 'Book ' + h.split()[1].rstrip('.'),
        title=lambda h, s: f'Chapter {FOODW[h.split()[2].rstrip(".")]} · {title_case(s)}'),
    'when-the-sleeper-wakes': dict(repo='When-the-Sleeper-Wakes_775', start=r'^CHAPTER I\. INSOMNIA$', chap=rf'^CHAPTER {R}\. .+$',
        title=roman_title(sep=r'\.\s+')),
    'looking-backward': dict(repo='Looking-Backward-2000-to-1887_624', start=r'^Chapter 1$', chap=r'^Chapter \d+$'),
    'flatland': dict(repo='Flatland--A-Romance-of-Many-Dimensions--Illustrated-_201', start=r'^PART I:  THIS WORLD$', start_n=1, end=r'^THE END\b', head_wrap='block',
        sec=r'^PART I+:\s+.+$', chap=r'^Section \d+\.\s+.+$',
        sec_title=lambda h: re.sub(r'^PART (I+):\s+(.+)$', r'Part \1', h),
        title=lambda h, s: re.sub(r'^Section (\d+)\.\s+(.+)$', r'Section \1 · \2', h)),
})

HANS = ["Hans and Gretel", "Holland", "The Silver Skates", "Hans and Gretel Find a Friend", "Shadows in the Home", "Sunbeams",
        "Hans Has His Way", "Introducing Jacob Poot and His Cousin", "The Festival of Saint Nicholas",
        "What the Boys Saw and Did in Amsterdam", "Big Manias and Little Oddities", "On the Way to Haarlem", "A Catastrophe", "Hans",
        "Homes", "Haarlem--The Boys Hear Voices", "The Man with Four Heads", "Friends in Need", "On the Canal",
        "Jacob Poot Changes the Plan", "Mynheer Kleef and His Bill of Fare", "The Red Lion Becomes Dangerous", "Before the Court",
        "The Beleaguered Cities", "Leyden", "The Palace in the Wood", "The Merchant Prince and the Sister-Princess",
        "Through the Hague", "A Day of Rest", "Homeward Bound", "Boys and Girls", "The Crisis", "Gretel and Hilda", "The Awakening",
        "Bones and Tongues", "A New Alarm", "The Father’s Return", "The Thousand Guilders", "Glimpses", "Looking for Work",
        "The Fairy Godmother", "The Mysterious Watch", "A Discovery", "The Race", "Joy in the Cottage",
        "Mysterious Disappearance of Thomas Higgs", "Broad Sunshine", "Conclusion"]
DOLW = {'FIRST': 1, 'SECOND': 2, 'THIRD': 3, 'FOURTH': 4, 'FIFTH': 5, 'SIXTH': 6, 'SEVENTH': 7, 'EIGHTH': 8, 'NINTH': 9,
        'TENTH': 10, 'ELEVENTH': 11, 'TWELFTH': 12, 'THIRTEENTH': 13, 'FOURTEENTH': 14, 'FIFTEENTH': 15, 'SIXTEENTH': 16,
        'SEVENTEENTH': 17, 'EIGHTEENTH': 18, 'NINETEENTH': 19, 'TWENTIETH': 20, 'TWENTY-FIRST': 21, 'LAST': 21}


def hans_chapters():
    n = {'i': 0}

    def f(h, s):
        n['i'] += 1
        return f"Chapter {n['i']} · {h.replace('--', ' — ')}"
    return f


CONFIG.update({
    # ---------- Step J ----------
    'gods-of-mars': dict(repo='The-Gods-of-Mars_64', start=r'^FOREWORD$', cut=[(r'^CONTENTS$', r'^CHAPTER I$', [])], chap=rf'^(FOREWORD|CHAPTER {R})$', sub=True,
        title=lambda h, s: 'Foreword' if h == 'FOREWORD' else f'Chapter {h.split()[1]} · {title_case(s)}'),
    'story-of-doctor-dolittle': dict(repo='The-Story-of-Doctor-Dolittle_501', end=r'^Transcriber’s Notes', start=r'^_THE FIRST CHAPTER_$', chap=r'^_THE [A-Z-]+ CHAPTER_$', sub=True,
        title=lambda h, s: f'Chapter {DOLW[h.strip("_").split()[1]]} · {title_case(s)}'),
    'anne-of-avonlea': dict(repo='Anne-of-Avonlea_47', start=r'^I$', chap=rf'^{R}$', sub=True, title=lambda h, s: f'Chapter {h} · {s}'),
    'little-men': dict(repo='Little-Men_2788', start=r'^CHAPTER I\. NAT$', start_n=1, chap=rf'^CHAPTER {R}\. .+$', title=roman_title(sep=r'\.\s+')),
    'what-katy-did': dict(repo='What-Katy-Did_8994', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$', sub=True),
    'enchanted-castle': dict(repo='The-Enchanted-Castle_34219', start=r'^CHAPTER I$', end=r'^UNWIN BROTHERS', chap=rf'^CHAPTER {R}$'),
    'hans-brinker': dict(repo='Hans-Brinker--Or-The-Silver-Skates_764', inline=r'\s?\*\{[^}]*\}', start=r'^Hans and Gretel$', start_n=1,
        chap='^(' + '|'.join(re.escape(n) for n in HANS) + ')$', title=hans_chapters()),
    'water-babies': dict(repo='The-Water-Babies--A-Fairy-Tale-for-a-Land-Baby_25564', start=r'^CHAPTER I$', end=r'^THE END$',
        chap=rf'^CHAPTER {R}( AND LAST)?$', title=lambda h, s: 'Chapter ' + h.split()[1]),
    'velveteen-rabbit': dict(repo='The-Velveteen-Rabbit_11757', replace=[(r'^HERE was once a velveteen rabbit', 'There was once a velveteen rabbit')], start=r'^There was once a velveteen rabbit', chap=r'^There was once a velveteen rabbit',
        title=lambda h, s: 'The Velveteen Rabbit', keep_head=True),
    'story-of-the-treasure-seekers': dict(repo='The-Story-of-the-Treasure-Seekers--13-Being-the-Adventures-of-the-Bastable-Children-in-Search-o__770',
        start=r'^CHAPTER 1\. ', chap=r'^CHAPTER \d+\. .+$', title=roman_title(sep=r'\.\s+')),
    'phoenix-and-the-carpet': dict(repo='The-Phoenix-and-the-Carpet_836', start=r'^CHAPTER 1\. THE EGG$', chap=r'^CHAPTER \d+\. .+$',
        title=roman_title(sep=r'\.\s+')),
})

# ====================== Second batch (same day) ======================
SILENCE = ['A PSYCHICAL INVASION', 'ANCIENT SORCERIES', 'THE NEMESIS OF FIRE', 'SECRET WORSHIP', 'THE CAMP OF THE DOG']
IMP = r'^(PROLOGUE|ADVENTURE OF [A-Z .’\'-]+|THE ENCOUNTER OF THE PAVEMENT|NOVEL OF [A-Z .’\'-]+|STRANGE STORY OF [A-Z .’\'-]+|HISTORY OF [A-Z .’\'-]+|THE RECOVERY OF THE GOLD TIBERIUS|EPILOGUE|INCIDENT OF [A-Z .’\'-]+)\.?$'

CONFIG.update({
    # ---------- Step K ----------
    'mystery-of-the-yellow-room': dict(repo='The-Mystery-of-the-Yellow-Room_1685', start=r'^CHAPTER I\. ', head_wrap='block',
        chap=rf'^CHAPTER {R}\. .+$', title=lambda h, s: re.sub(rf'^CHAPTER ({R})\. (.+?)\.?$', r'Chapter \1 · \2', h)),
    'john-silence': dict(repo='John-Silence-Physician-Extraordinary_49222', start=r'^CASE I$', start_n=1, end=r'^_?Printed by_? MORRISON', sec=r'^CASE [IV]+$',
        chap='^(' + '|'.join(SILENCE) + ')$', drop=rf'^{R}$',
        sec_title=lambda h: '', prefix=False, title=lambda h, s: title_case(h)),
    'lady-susan': dict(repo='Lady-Susan_946', start=r'^I$', chap=rf'^({R}|CONCLUSION)$', sub=True,
        title=lambda h, s: 'Conclusion' if h == 'CONCLUSION' else f'Letter {h} · {title_case(s)}'),
    'deerslayer': dict(repo='The-Deerslayer_3285', start=r'^Chapter I\.$', chap=rf'^Chapter {R}\.?$', title=lambda h, s: h.rstrip('.')),
    'war-in-the-air': dict(repo='The-War-in-the-Air_780', start=r'^CHAPTER I\. ', chap=rf'^(CHAPTER {R}\. .+|THE EPILOGUE)$', head_wrap=True,
        drop=r'^\d{1,2}$', title=lambda h, s: 'Epilogue' if h == 'THE EPILOGUE' else roman_title(sep=r'\.\s+')(h, s)),
    'little-dorrit': dict(repo='Little-Dorrit_963', start=r'^BOOK THE FIRST: POVERTY$', start_n=1, sec=r'^BOOK THE (FIRST|SECOND): .+$',
        chap=r'^CHAPTER \d+\.? .+$', sec_title=lambda h: 'Book ' + ORDW[h.split()[2].rstrip(':')],
        title=lambda h, s: re.sub(r'^CHAPTER (\d+)\.? (.+)$', r'Chapter \1 · \2', h)),
    'cossacks': dict(repo='The-Cossacks--A-Tale-of-1852_4761', start=r'^Chapter I$', chap=rf'^Chapter {R}$'),
    'anne-of-the-island': dict(repo='Anne-of-the-Island_51', start=r'^Chapter I$', chap=rf'^(Chapter )?{R}$', sub=True,
        title=lambda h, s: f'Chapter {h.split()[-1]} · {s}'),
    'wisdom-of-father-brown': dict(repo='The-Wisdom-of-Father-Brown_223', start=r'^ONE -- ', chap=r'^[A-Z]+\.? -- .+$',
        title=lambda h, s: h.split(' -- ', 1)[1].strip()),
    'three-impostors': dict(repo='The-Three-Impostorsor-The-Transmutations_35517', start=r'^PROLOGUE\.$', end=r'^THE END\.$', chap=IMP,
        head_wrap=True, title=lambda h, s: title_case(h)),
})

NUMWORD = {'ONE': 'One', 'TWO': 'Two', 'THREE': 'Three'}

CONFIG.update({
    # ---------- Step L ----------
    'sylvias-lovers': dict(repo='Sylvia-s-Lovers---Complete_4537', start=r'^CHAPTER I$', end=r'^THE END\.$', chap=rf'^CHAPTER {R}\.?$', sub=True,
        drop=r'^(VOL\. [IV]+\.?|VOLUME [IV]+\.?)$', title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")} · {title_case(s)}'),
    'rob-roy': dict(repo='Rob-Roy---Complete_7025', start=r'^VOLUME ONE$', end=r'^NOTES TO ROB ROY\.$', sec=r'^VOLUME (ONE|TWO|THREE)$',
        chap=r'^(CHAPTER [A-Z-]+\.?|POSTSCRIPT\.)$', noprefix=r'^Postscript$', drop_para=r'^(\* |END OF VOLUME|ROB ROY$)',
        sec_title=lambda h: 'Volume ' + NUMWORD[h.split()[1]], title=lambda h, s: title_case(h)),
    'warlord-of-mars': dict(repo='Warlord-of-Mars_68', start=r'^ON THE RIVER ISS$', chap=r'^[A-Z][A-Z ,’\'-]{3,}$', title=lambda h, s: title_case(h)),
    'our-mutual-friend': dict(repo='Our-Mutual-Friend_883', start=r'^Chapter 1$', end=r'^POSTSCRIPT$', sec=r'^BOOK THE [A-Z]+ -- .+$',
        chap=r'^Chapter \d+$', sub=True, first_sec='Book I',
        sec_title=lambda h: 'Book ' + {'FIRST': 'I', 'SECOND': 'II', 'THIRD': 'III', 'FOURTH': 'IV'}[h.split()[2].rstrip('.')]),
    'fathers-and-sons': dict(repo='Fathers-and-Sons_47935', start=r'^I$', chap=rf'^{R}$', title=lambda h, s: 'Chapter ' + h),
    'annes-house-of-dreams': dict(repo='Anne-s-House-of-Dreams_544', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$', sub=True),
    'big-bow-mystery': dict(repo='The-Big-Bow-Mystery_28164', start=r'^CHAPTER I\.$', end=r'^THE END\.$', chap=rf'^CHAPTER {R}\.$',
        title=lambda h, s: 'Chapter ' + h.split()[1].rstrip('.')),
    'house-on-the-borderland': dict(repo='The-House-on-the-Borderland_10002', start=r'^_I_$', chap=rf'^_{R}_$', sub=True,
        title=lambda h, s: f'Chapter {h.strip("_")} · {title_case(s)}'),
    'shirley': dict(repo='Shirley_30486', start=r'^CHAPTER I\.$', end=r'^THE END\.$', inline=r'\s\[fairy\]', chap=rf'^CHAPTER {R}\.$', sub=True,
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")} · {title_case(s)}'),
    'rupert-of-hentzau': dict(repo='Rupert-of-Hentzau--From-The-Memoirs-of-Fritz-Von-Tarlenheim--13-Sequel-to-The-Prisoner-of-Zend__1145',
        start=r'^CHAPTER I\. ', chap=rf'^CHAPTER {R}\. .+$', head_wrap=True, title=roman_title(sep=r'\.\s+')),
})

CONFIG.update({
    # ---------- Step M ----------
    'at-the-earths-core': dict(repo='At-the-Earth-s-Core_123', start=r'^PROLOGUE$', start_n=1, chap=rf'^(PROLOGUE|{R})$', sub=True,
        title=lambda h, s: 'Prologue' if h == 'PROLOGUE' else f'Chapter {h} · {title_case(s)}'),
    'dombey-and-son': dict(repo='Dombey-and-Son_821', start=r'^CHAPTER 1\. Dombey and Son$', chap=r'^CHAPTER \d+\. .+$', head_wrap='block',
        title=lambda h, s: re.sub(r'^CHAPTER (\d+)\. (.+?)\.?$', r'Chapter \1 · \2', h)),
    'the-gambler': dict(repo='The-Gambler_2197', start=r'^I$', chap=rf'^{R}$', title=lambda h, s: 'Chapter ' + h),
    'wouldbegoods': dict(repo='The-Wouldbegoods--Being-the-Further-Adventures-of-the-Treasure-Seekers_794', start=r'^CHAPTER 1\. THE JUNGLE$',
        chap=r'^CHAPTER \d+\. .+$', head_wrap=True, title=roman_title(sep=r'\.\s+')),
    'old-man-in-the-corner': dict(repo='The-Old-Man-in-the-Corner_10556', start=r'^CHAPTER I$', end=r'^THE END$', chap=rf'^CHAPTER {R}$', sub=True),
    'ghost-pirates': dict(repo='The-Ghost-Pirates_10966', start=r'^I$', chap=rf'^({R}|APPENDIX)$', sub=True,
        title=lambda h, s: 'Appendix · ' + s.strip('_') if h == 'APPENDIX' else f'Chapter {h} · {title_case(s)}'),
    'enchanted-april': dict(repo='The-Enchanted-April_16389', replace=[(r"^It began in a Woman's Club", "Chapter 1\n\nIt began in a Woman's Club")],
        start=r'^Chapter 1$', chap=r'^Chapter \d+$'),
    'nada-the-lily': dict(repo='Nada-the-Lily_1207', start=r'^INTRODUCTION$', chap=rf'^(INTRODUCTION|CHAPTER {R}\. .+)$',
        title=lambda h, s: 'Introduction' if h == 'INTRODUCTION' else roman_title(sep=r'\.\s+')(h, s)),
    'land-that-time-forgot': dict(repo='The-Land-That-Time-Forgot_551', start=r'^Chapter 1$', chap=r'^Chapter \d+$'),
    'old-curiosity-shop': dict(repo='The-Old-Curiosity-Shop_700', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$'),
})

CONFIG.update({
    # ---------- Step N ----------
    'the-possessed': dict(repo='The-Possessed--The-Devils-_8117', start=r'^PART I$', end=r'^THE END$', sec=r'^PART I+$',
        chap=rf'^CHAPTER {R}\. .+$', head_wrap=True, sec_title=lambda h: title_case(h),
        title=lambda h, s: roman_title(sep=r'\.\s+')(h.split('.  ')[0], s)),
    'story-of-the-amulet': dict(repo='The-Story-of-the-Amulet_837', inline=r'\s?\[(Drawing|Hieroglyphics|Picture|Diagram)[^\]]*\]', start=r'^CHAPTER 1\. THE PSAMMEAD$', chap=r'^CHAPTER \d+\. .+$',
        title=roman_title(sep=r'\.\s+')),
    'mystery-of-a-hansom-cab': dict(repo='The-Mystery-of-a-Hansom-Cab_4223', start=r'^CHAPTER I\.$', chap=rf'^CHAPTER {R}\.$', sub=True,
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")} · {title_case(s)}'),
    'wieland': dict(repo='Wieland--Or-The-Transformation--An-American-Tale_792', start=r'^Chapter I$', chap=rf'^Chapter {R}$'),
    'under-the-greenwood-tree': dict(repo='Under-the-Greenwood-Tree--Or-The-Mellstock-Quire--13-A-Rural-Painting-of-the-Dutch-School_2662',
        start=r'^PART THE FIRST', sec=r'^PART THE [A-Z]+(--|: ).+$', chap=rf'^CHAPTER {R}: .+$',
        sec_title=lambda h: 'Part ' + {'FIRST': 'I', 'SECOND': 'II', 'THIRD': 'III', 'FOURTH': 'IV', 'FIFTH': 'V'}[re.split(r'--|:', h)[0].split()[2]],
        title=roman_title(sep=r':\s+')),
    'catriona': dict(repo='Catriona_589', start=r'^CATRIONA—Part I—', end=r'^Footnotes$', sec=r'^(CATRIONA—Part I|PART II)—.+$', chap=rf'^(CHAPTER {R}—.+|CONCLUSION)$',
        noprefix=r'^Conclusion$', sec_title=lambda h: 'Part II' if h.startswith('PART II') else 'Part I',
        title=lambda h, s: 'Conclusion' if h == 'CONCLUSION' else roman_title(sep='—')(h, s)),
    'robur-the-conqueror': dict(repo='Robur-the-Conqueror_3808', drop_para=r'^—End of Voyage', start=r'^Chapter I$', chap=rf'^Chapter {R}$', sub=True),
    'adam-bede': dict(repo='Adam-Bede_507', start=r'^Book One$', end=r'^SELECTED BIBLIOGRAPHY$', sec=r'^Book [A-Z][a-z]+$',
        chap=rf'^(Chapter {R}|Epilogue)$', sub=True, noprefix=r'^Epilogue'),
    'poor-folk': dict(repo='Poor-Folk_2302', replace=[(r'^April 8th$', '@@START@@\n\nApril 8th')], start=r'^@@START@@$', chap=r'^@@START@@$',
        title=lambda h, s: 'Poor Folk', split=6000),
    'little-lord-fauntleroy': dict(repo='Little-Lord-Fauntleroy_479', start=r'^I$', chap=rf'^{R}$', title=lambda h, s: 'Chapter ' + h),
})

RICK = ['THE PHANTOM ‘RICKSHAW', 'MY OWN TRUE GHOST STORY', 'THE STRANGE RIDE OF MORROWBIE JUKES', 'THE MAN WHO WOULD BE KING',
        '“THE FINEST STORY IN THE WORLD”']
BENSON = ['THE ROOM IN THE TOWER', 'THE DUST-CLOUD', 'GAVON’S EVE', 'THE CONFESSION OF CHARLES LINKWORTH', 'AT ABDUL ALI’S GRAVE',
          'THE SHOOTINGS OF ACHNALEISH', 'HOW FEAR DEPARTED FROM THE LONG GALLERY', 'CATERPILLARS', 'THE CAT', 'THE BUS-CONDUCTOR',
          'THE MAN WHO WENT TOO FAR', 'BETWEEN THE LIGHTS', 'OUTSIDE THE DOOR', 'THE TERROR BY NIGHT', 'THE OTHER BED',
          'THE THING IN THE HALL', 'THE HOUSE WITH THE BRICK-KILN']

CONFIG.update({
    # ---------- Step O ----------
    'the-lodger': dict(repo='The-Lodger_2014', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$'),
    'room-in-the-tower': dict(repo='The-room-in-the-tower-and-other-stories_72421', start=r'^THE ROOM IN THE TOWER$', start_n=1,
        end=r'^TURNBULL AND SPEARS', chap='^(' + '|'.join(re.escape(n) for n in BENSON) + ')$', title=lambda h, s: title_case(h)),
    'lorna-doone': dict(repo='Lorna-Doone--A-Romance-of-Exmoor_840', drop_para=r'^\[Also known as', inline=r'\s?\[Greek( word)?\]', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$', sub=True),
    'white-company': dict(repo='The-White-Company_903', start=r'^CHAPTER I\. HOW THE BLACK SHEEP', chap=rf'^CHAPTER {R}\. .+$', head_wrap=True,
        title=lambda h, s: roman_title(sep=r'\.\s+')(h.rstrip('.'), s)),
    'five-weeks-in-a-balloon': dict(repo='Five-Weeks-in-a-Balloon--13-Or-Journeys-and-Discoveries-in-Africa-by-Three-Englishmen_3526',
        start=r'^CHAPTER FIRST\.$', chap=r'^CHAPTER [A-Z-]+\.$', title=lambda h, s: title_case(h)),
    'daniel-deronda': dict(repo='Daniel-Deronda_7469', start=r'^BOOK I\.--', sec=rf'^BOOK {R}\.--.+$', chap=rf'^CHAPTER {R}\.$',
        sec_title=lambda h: 'Book ' + h.split('.')[0].split()[1], title=lambda h, s: 'Chapter ' + h.split()[1].rstrip('.')),
    'quo-vadis': dict(repo='Quo-Vadis--A-Narrative-of-the-Time-of-Nero_2853', start=r'^Chapter I$', chap=rf'^(Chapter {R}|EPILOGUE)$',
        title=lambda h, s: 'Epilogue' if h == 'EPILOGUE' else h, rename={'Chapter XXVI (2)': 'Chapter XXXVI'}),
    'daddy-long-legs': dict(repo='Daddy-Long-Legs_157', replace=[(r'^[ \t]*215 FERGUSSEN HALL', '\n@@LETTERS@@\n\n215 FERGUSSEN HALL')],
        start=r'^Blue Wednesday$', chap=r'^(Blue Wednesday|@@LETTERS@@)$', split=6000,
        title=lambda h, s: 'Blue Wednesday' if h.startswith('Blue') else 'The Letters'),
    'law-and-the-lady': dict(repo='The-Law-and-the-Lady_1622', start=r'^PART I\. ', sec=r'^PART [IV]+\. .+$', chap=rf'^CHAPTER {R}\.( .+)?$', sub=True,
        sec_title=lambda h: 'Part ' + h.split()[1].rstrip('.'),
        title=lambda h, s: roman_title(sep=r'\.\s*')(h.rstrip('.'), '') if len(h.split()) > 2 else f'Chapter {h.split()[1].rstrip(".")} · {title_case(s)}'),
    'phantom-rickshaw': dict(repo='The-Phantom-Rickshaw-and-Other-Ghost-Stories_2806', start=r'^THE PHANTOM ‘RICKSHAW$',
        chap='^(' + '|'.join(re.escape(n) for n in RICK) + ')$',
        title=lambda h, s: {'THE PHANTOM ‘RICKSHAW': 'The Phantom ‘Rickshaw', '“THE FINEST STORY IN THE WORLD”': '“The Finest Story in the World”'}.get(h, title_case(h))),
})

JB2 = ['HOW FEAR CAME', 'THE MIRACLE OF PURUN BHAGAT', 'LETTING IN THE JUNGLE', 'THE UNDERTAKERS', 'THE KING’S ANKUS', 'QUIQUERN',
       'RED DOG', 'THE SPRING RUNNING']
NUMS = {w: i + 1 for i, w in enumerate(['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE',
        'THIRTEEN', 'FOURTEEN', 'FIFTEEN', 'SIXTEEN', 'SEVENTEEN', 'EIGHTEEN', 'NINETEEN', 'TWENTY', 'TWENTY-ONE', 'TWENTY-TWO'])}

CONFIG.update({
    # ---------- Step P ----------
    'blue-castle': dict(repo='The-Blue-Castle-a-novel_67979', start=r'^CHAPTER I$', start_n=1, end=r'^THE END$', chap=rf'^CHAPTER {R}$'),
    'return-of-tarzan': dict(repo='The-Return-of-Tarzan_81', start=r'^Chapter I$', chap=r'^Chapter (I|\d+)$', sub=True,
        title=lambda h, s: f"Chapter {h.split()[1].replace('I', '1') if h.split()[1] == 'I' else h.split()[1]} · {s}"),
    'off-on-a-comet': dict(repo='Off-on-a-Comet--a-Journey-through-Planetary-Space_1353', start=r'^BOOK I\.$', end=r'^Note: I have omitted the designation', inline=r'\s?\[(illustration\s+omitted|page\s+intentionally\s+blank)\]',
        sec=r'^BOOK I+\.$', chap=rf'^CHAPTER {R}\.? .+$', head_wrap=True, sec_title=lambda h: title_case(h.rstrip('.')),
        drop_para=r'^END OF FIRST BOOK', title=roman_title(sep=r'\.?\s+')),
    'woodlanders': dict(repo='The-Woodlanders_482', start=r'^CHAPTER I\.$', chap=rf'^CHAPTER {R}\.$', title=lambda h, s: 'Chapter ' + h.split()[1].rstrip('.')),
    'second-jungle-book': dict(repo='The-Second-Jungle-Book_1937', start=r'^HOW FEAR CAME$', chap='^(' + '|'.join(JB2) + ')$',
        title=lambda h, s: title_case(h)),
    'greenmantle': dict(repo='Greenmantle_559', start=r'^CHAPTER ONE$', chap=r'^CHAPTER [A-Z-]+$', sub=True,
        title=lambda h, s: f'Chapter {NUMS[h.split()[1]]} · {s}'),
    'poison-belt': dict(repo='The-Poison-Belt_126', start=r'^Chapter I$', chap=rf'^Chapter {R}$', sub=True),
    'the-warden': dict(repo='The-Warden_619', start=r'^Chapter I$', chap=rf'^Chapter {R}$', sub=True),
    'prince-and-the-pauper': dict(repo='The-Prince-and-the-Pauper_1837', start=r'^CHAPTER I\. ', end=r'^FOOTNOTES AND TWAIN', chap=rf'^(CHAPTER {R}\. .+|CONCLUSION\. .+)$',
        title=lambda h, s: re.sub(rf'^CHAPTER ({R})\. (.+?)\.?$', lambda m: f'Chapter {m.group(1)} · {m.group(2)}', h)),
})

CONFIG.update({
    # ---------- Step Q ----------
    'the-virginian': dict(repo='The-Virginian--A-Horseman-of-the-Plains_1298', start=r'^I\. ENTER THE MAN$', chap=rf'^{R}\. .+$',
        title=lambda h, s: re.sub(rf'^({R})\. (.+)$', lambda m: f'Chapter {m.group(1)} · {title_case(m.group(2))}', h)),
    'the-last-man': dict(repo='The-Last-Man_18247', start=r'^INTRODUCTION\.$', end=r'^THE END\.$', sec=r'^VOL\. I+\.$',
        chap=rf'^(INTRODUCTION\.|CHAPTER {R}\.)$', first_sec='Volume I', noprefix=r'^Introduction$',
        sec_title=lambda h: 'Volume ' + h.split()[1].rstrip('.'),
        title=lambda h, s: 'Introduction' if h.startswith('INTRO') else 'Chapter ' + h.split()[1].rstrip('.')),
    'henry-esmond': dict(repo='The-History-of-Henry-Esmond-Esq.-a-Colonel-in-the-Service-of-Her-Majesty-Queen-Anne_2511',
        start=r'^BOOK I$', sec=r'^BOOK I+\.?$', chap=rf'^CHAPTER {R}\.?$', sub=True, sub_max=200,
        sec_title=lambda h: 'Book ' + h.split()[1].rstrip('.'),
        title=lambda h, s: f'Chapter {h.split()[1].rstrip(".")}' + (f' · {title_case(s)}' if s else '')),
    'eight-cousins': dict(repo='Eight-Cousins_2726', start=r'^Chapter 1--', chap=r'^Chapter \d+--.+$',
        title=lambda h, s: re.sub(r'^Chapter (\d+)--(.+)$', r'Chapter \1 · \2', h)),
    'riders-of-the-purple-sage': dict(repo='Riders-of-the-Purple-Sage_1300', start=r'^CHAPTER I\. LASSITER$', chap=rf'^CHAPTER {R}\. .+$',
        title=roman_title(sep=r'\.\s+')),
    'erewhon': dict(repo='Erewhon--Or-Over-the-Range_1906', start=r'^CHAPTER I: ', end=r'^Footnotes$', chap=rf'^CHAPTER {R}: .+$', head_wrap=True,
        title=roman_title(sep=r':\s+')),
    'mary-barton': dict(repo='Mary-Barton_2153', start=r'^I\.\s+A MYSTERIOUS DISAPPEARANCE\.$', chap=rf'^{R}\.\s+\S.+$',
        title=lambda h, s: re.sub(rf'^({R})\.\s+(.+?)\.?$', lambda m: f'Chapter {m.group(1)} · {title_case(m.group(2))}', h)),
    'old-fashioned-girl': dict(repo='An-Old-Fashioned-Girl_2787', start=r'^CHAPTER I\. POLLY ARRIVES$', chap=rf'^CHAPTER {R}\. .+$',
        title=roman_title(sep=r'\.\s+')),
    'moonfleet': dict(repo='Moonfleet_10743', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$', sub=True),
    'connecticut-yankee': dict(repo='A-Connecticut-Yankee-in-King-Arthur-s-Court_86', start=r'^A WORD OF EXPLANATION$',
        chap=rf'^(A WORD OF EXPLANATION|CHAPTER {R}|FINAL P\.S\. BY M\.T\.)$', sub=True, drop=r'^THE TALE OF THE LOST LAND$',
        title=lambda h, s: 'A Word of Explanation' if h.startswith('A WORD') else 'Final P.S. by M.T.' if h.startswith('FINAL') else f'Chapter {h.split()[1]} · {title_case(s)}'),
})

AMB = {w: str(i + 1) for i, w in enumerate(['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Eleventh', 'Twelfth'])}

CONFIG.update({
    # ---------- Step R ----------
    'the-ambassadors': dict(repo='The-Ambassadors_432', start=r'^Book First$', sec=r'^Book [A-Z][a-z]+$', chap=rf'^{R}$', drop=r'^Volume I+$',
        sec_title=lambda h: 'Book ' + AMB[h.split()[1]], title=lambda h, s: 'Chapter ' + h),
    'what-katy-did-at-school': dict(repo='What-Katy-Did-at-School_5141', replace=[(r'^CHAPTER II\.\s*$', 'CHAPTER II.  A NEW YEAR AND A NEW PLAN.')],
        drop_para=r'^A NEW YEAR AND A NEW PLAN\.$', start=r'^CHAPTER I\.  CONIC', chap=rf'^CHAPTER {R}\.\s+.+$',
        title=lambda h, s: roman_title(sep=r'\.\s+')(h.rstrip('.'), s)),
    'black-tulip': dict(repo='The-Black-Tulip_965', start=r'^Chapter 1\. ', chap=r'^Chapter \d+\. .+$', head_wrap='block',
        title=lambda h, s: re.sub(r'^Chapter (\d+)\. (.+?)\.?$', r'Chapter \1 · \2', h)),
    'iron-heel': dict(repo='The-Iron-Heel_1164', drop_para=r'^THE IRON HEEL$', start=r'^FOREWORD$', chap=rf'^(FOREWORD|CHAPTER {R})$', sub=True,
        title=lambda h, s: 'Foreword' if h == 'FOREWORD' else f'Chapter {h.split()[1]} · {title_case(s)}'),
    'puddnhead-wilson': dict(repo='The-Tragedy-of-Pudd-nhead-Wilson_102', start=r'^CHAPTER I\.$', end=r"^Transcriber's Notes$", chap=rf'^(CHAPTER {R}\.|CONCLUSION\.?)$',
        sub=True, sub_max=60, title=lambda h, s: 'Conclusion' if h.startswith('CONCL') else f'Chapter {h.split()[1].rstrip(".")}'),
    'pollyanna-grows-up': dict(repo='Pollyanna-Grows-Up_6100', start=r'^CHAPTER I$', end=r'^THE END$', chap=rf'^CHAPTER {R}$', sub=True),
    'michael-strogoff': dict(repo='Michael-Strogoff--Or-The-Courier-of-the-Czar_1842', start=r'^BOOK I$', sec=r'^BOOK I+$', chap=rf'^CHAPTER {R} .+$',
        sec_title=lambda h: title_case(h), title=roman_title(sep=r'\s+')),
    'news-from-nowhere': dict(repo='News-from-Nowhere--Or-An-Epoch-of-Rest--13-Being-Some-Chapters-from-a-Utopian-Romance_3261', start=r'^CHAPTER I: ',
        chap=rf'^CHAPTER {R}: .+$', head_wrap=True, title=lambda h, s: roman_title(sep=r':\s+')(h.replace('--', ' — '), s)),
    'custom-of-the-country': dict(repo='The-Custom-of-the-Country_11052', start=r'^I$', end=r'^THE END$', chap=rf'^{R}$', sec=r'^BOOK [IV]+\.?$',
        sec_title=lambda h: title_case(h.rstrip('.')), first_sec='', title=lambda h, s: 'Chapter ' + h),
    'princess-and-curdie': dict(repo='The-Princess-and-Curdie_709', start=r'^CHAPTER 1$', chap=r'^CHAPTER \d+$', sub=True),
})

CONFIG.update({
    # ---------- Step S ----------
    'sea-hawk': dict(repo='The-Sea-Hawk_3294', start=r'^PART I\. ', sec=r'^PART I+\. .+$', chap=rf'^CHAPTER {R}\. .+$',
        sec_title=lambda h: 'Part ' + h.split()[1].rstrip('.'), title=roman_title(sep=r'\.\s+')),
    'coming-race': dict(repo='The-Coming-Race_1951', start=r'^Chapter I\.$', chap=rf'^Chapter {R}\.$', title=lambda h, s: h.rstrip('.')),
    'song-of-the-lark': dict(repo='The-Song-of-the-Lark_44', start=r'^PART I\. FRIENDS', end=r'^THE END$', sec=r'^PART [IV]+\. .+$',
        chap=rf'^({R}|EPILOGUE)$', noprefix=r'^Epilogue$', sec_title=lambda h: 'Part ' + h.split()[1].rstrip('.'),
        title=lambda h, s: 'Epilogue' if h == 'EPILOGUE' else 'Chapter ' + h),
    'back-of-the-north-wind': dict(repo='At-the-Back-of-the-North-Wind_225', start=r'^CHAPTER I\. THE HAY-LOFT$', chap=rf'^CHAPTER {R}\. .+$',
        title=roman_title(sep=r'\.\s+')),
    'typee': dict(repo='Typee--A-Romance-of-the-South-Seas_1900', start=r'^CHAPTER ONE$', chap=r'^(CHAPTER [A-Z-]+|THE STORY OF TOBY)$',
        title=lambda h, s: 'The Story of Toby' if h.startswith('THE STORY') else f'Chapter {NUMS.get(h.split()[1], h.split()[1].title())}'),
    'blithedale-romance': dict(repo='The-Blithedale-Romance_2081', start=r'^I\. OLD MOODIE$', chap=rf'^{R}\. .+$',
        title=lambda h, s: re.sub(rf'^({R})\. (.+)$', lambda m: f'Chapter {m.group(1)} · {title_case(m.group(2))}', h)),
    'marvelous-land-of-oz': dict(repo='The-Marvelous-Land-of-Oz_54', start=r'^\d+\s{5,}Tip Manufactures', chap=r'^\d+\s{5,}\S.+$', drop=r'(?i)^(\d+|(\d+\s+)?(full page )?line-art drawing\.?)$',
        title=None),
    'four-feathers': dict(repo='The-Four-Feathers_18883', start=r'^CHAPTER I$', start_n=0, end=r'^THE COURTSHIP OF MAURICE BUCKLER$', drop_para=r'^By A\. E\. W\. Mason$',
        chap=rf'^CHAPTER {R}$', sub=True),
    'main-street': dict(repo='Main-Street_543', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$', drop=rf'^{R}$'),
    'ozma-of-oz': dict(repo='Ozma-of-Oz_486', start=r'^1\.  The Girl in the Chicken Coop$', start_n=-1, chap=r'^\d+\.  .+$',
        title=lambda h, s: re.sub(r'^(\d+)\.\s+(.+)$', r'Chapter \1 · \2', h)),
})


def _oz_titles():
    n = {'i': 0}

    def f(h, s):
        n['i'] += 1
        return f"Chapter {n['i']} · {re.sub(r'^\d+\s+', '', h)}"
    return f


CONFIG['marvelous-land-of-oz']['title'] = _oz_titles()


NILS = ["THE BOY", "AKKA FROM KEBNEKAISE", "THE WONDERFUL JOURNEY OF NILS", "GLIMMINGE CASTLE", "THE GREAT CRANE DANCE ON KULLABERG", "IN RAINY WEATHER", "THE STAIRWAY WITH THE THREE STEPS", "BY RONNEBY RIVER", "KARLSKRONA", "THE TRIP TO OeLAND", "OeLAND'S SOUTHERN POINT", "THE BIG BUTTERFLY", "LITTLE KARL'S ISLAND", "TWO CITIES", "THE LEGEND OF SMALAND", "THE CROWS", "THE OLD PEASANT WOMAN", "FROM TABERG TO HUSKVARNA", "THE BIG BIRD LAKE", "ULVASA-LADY", "THE HOMESPUN CLOTH", "THE STORY OF KARR AND GRAYSKIN", "THE WIND WITCH", "THE BREAKING UP OF THE ICE", "THUMBIETOT AND THE BEARS", "THE FLOOD", "DUNFIN", "STOCKHOLM", "GORGO, THE EAGLE", "ON OVER GAeSTRIKLAND", "A DAY IN HAeLSINGLAND", "IN MEDELPAD", "A MORNING IN ANGERMANLAND", "WESTBOTTOM AND LAPLAND", "OSA, THE GOOSE GIRL, AND LITTLE MATS", "WITH THE LAPLANDERS", "HOMEWARD BOUND!", "LEGENDS FROM HAeRJEDALEN", "VERMLAND AND DALSLAND", "THE TREASURE ON THE ISLAND", "THE JOURNEY TO VEMMINGHOeG", "HOME AT LAST", "THE PARTING WITH THE WILD GEESE"]
ARABIAN = ["The Arabian Nights", "The Story of the Merchant and the Genius", "The Story of the First Old Man and of the Hind", "The Story of the Second Old Man, and of the Two Black Dogs", "The Story of the Fisherman", "The Story of the Greek King and the Physician Douban", "The Story of the Husband and the Parrot", "The Story of the Vizir Who Was Punished", "The Story of the Young King of the Black Isles", "The Story of the Three Calenders, Sons of Kings,", "The Story of the First Calender, Son of a King", "The Story of the Envious Man and of Him Who Was Envied", "The Story of the Second Calendar, Son of a King", "The Story of the Third Calendar, Son of a King", "The Seven Voyages of Sindbad the Sailor", "First Voyage", "Second Voyage", "Third Voyage", "Fourth Voyage", "Fifth Voyage", "Sixth Voyage", "Seventh and Last Voyage", "The Little Hunchback", "The Story of the Barber's Fifth Brother", "The Story of the Barber's Sixth Brother", "The Adventures of Prince Camaralzaman and the Princess Badoura", "Noureddin and the Fair Persian", "Aladdin and the Wonderful Lamp", "The Adventures of Haroun-al-Raschid, Caliph of Bagdad", "The Story of the Blind Baba-Abdalla", "The Story of Sidi-Nouman", "The Story of Ali Colia, Merchant of Bagdad", "The Enchanted Horse", "The Story of Two Sisters Who Were Jealous of Their Younger Sister"]
PARTO = {'FIRST': 'I', 'SECOND': 'II', 'THIRD': 'III'}

CONFIG.update({
    # ---------- Step T ----------
    'babbitt': dict(repo='Babbitt_1156', inline=r'\s?\{illustration omitted[^}]*\}', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$', drop=rf'^{R}$'),
    'wonderful-adventures-of-nils': dict(repo='The-Wonderful-Adventures-of-Nils_10935', start=r'^THE BOY$', end=r'^TABLE OF PRONUNCIATION$',
        chap='^(' + '|'.join(re.escape(n) for n in NILS) + ')$',
        title=lambda h, s: title_case(h.replace('Oe', 'Ö').replace('Ae', 'Ä').replace('OE', 'Ö')).replace('ö', 'ö')),
    'sister-carrie': dict(repo='Sister-Carrie_5267', start=r'^CHAPTER I$', end=r'^THE END$', chap=rf'^CHAPTER {R}$', sub=True),
    'arabian-nights': dict(repo='The-Arabian-Nights-Entertainments_128', start=r'^The Arabian Nights$', start_n=1, head_wrap='block',
        chap='^(' + '|'.join(re.escape(n) for n in ARABIAN) + ')( and of Five Ladies of Bagdad)?$', title=lambda h, s: h.rstrip(',')),
    'this-side-of-paradise': dict(repo='This-Side-of-Paradise_805', start=r'^BOOK ONE--', end=r'^Appendix: Production notes', sec=r'^BOOK (ONE|TWO)--.+$',
        chap=r'^(CHAPTER \d+\. .+|INTERLUDE)$', noprefix=r'^Interlude', sec_title=lambda h: 'Book ' + {'ONE': '1', 'TWO': '2'}[h.split()[1].split('--')[0]],
        title=lambda h, s: 'Interlude' if h == 'INTERLUDE' else re.sub(r'^CHAPTER (\d+)\. (.+)$', r'Chapter \1 · \2', h)),
    'voyage-out': dict(repo='The-Voyage-Out_144', start=r'^Chapter I$', chap=rf'^Chapter {R}$'),
    'dubliners': dict(repo='Dubliners_2814', start=r'^THE SISTERS$', start_n=-1,
        chap=r'^(THE SISTERS|AN ENCOUNTER|ARABY|EVELINE|AFTER THE RACE|TWO GALLANTS|THE BOARDING HOUSE|A LITTLE CLOUD|COUNTERPARTS|CLAY|A PAINFUL CASE|IVY DAY IN THE COMMITTEE ROOM|A MOTHER|GRACE|THE DEAD)$',
        title=lambda h, s: title_case(h)),
    'portrait-of-the-artist': dict(repo='A-Portrait-of-the-Artist-as-a-Young-Man_4217', start=r'^Chapter I$', start_n=1, chap=rf'^Chapter {R}$'),
    'sons-and-lovers': dict(repo='Sons-and-Lovers_217', start=r'^PART ONE$', end=r'^THE END$', sec=r'^PART (ONE|TWO)$', chap=rf'^CHAPTER {R}$', sub=True,
        sec_title=lambda h: title_case(h)),
    'martin-eden': dict(repo='Martin-Eden_1056', start=r'^CHAPTER I$', chap=rf'^CHAPTER {R}$'),
    'nostromo': dict(repo='Nostromo--A-Tale-of-the-Seaboard_2021', start=r'^PART FIRST THE SILVER OF THE MINE$', start_n=-1,
        sec=r'^PART (FIRST|SECOND|THIRD) .+$', chap=r'^CHAPTER [A-Z-]+$',
        sec_title=lambda h: 'Part ' + PARTO[h.split()[1]], title=lambda h, s: f'Chapter {NUMS[h.split()[1]]}'),
})
