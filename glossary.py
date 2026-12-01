"""Tap-to-explain (user request, Dec 2026, "popups of unique terminology, such as in The Sidereal Oracle"): small
buttons beside each part of the screen; each opens a short explanation of one term or name.

Two kinds of entry:
  * TERMS below: the app's own ideas and Dee's technical words (Heptarchic day, the six watches, Aethyrs...), in the
    app's own words, with the source pages the app's tables already cite (Peterson, John Dee's Five Books of Mystery;
    James, The Enochian Evocation of Dr John Dee).
  * glossary_names.csv: one row per angelic name the app shows (the 7 Kings and their Princes, Carmara and Hagonel,
    the 12 zodiac Kings, the 91 Governors of the Parts of the Earth, the 30 Aethyrs, the 21 letters). Each was looked
    up in D. C. Laycock, The Complete Enochian Dictionary (rev. ed. 1994, Weiser 2001) and is cited by its page. The
    text is the app's own wording; nothing is copied from the book. Where Laycock disagrees with the app's sources
    (Butmono's planet; the compass points of eight zodiac Kings) the entry says so, and the app keeps its sources.
    The table can be edited in Excel like the other CSV files (keep the key column as it is).

Each term is explained once per page (as in The Sidereal Oracle): app.py calls new_page() at the start of every run.
"""
import inspect
import os

import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
LAYCOCK = 'Laycock, *The Complete Enochian Dictionary*'
PETERSON = "Peterson, *John Dee's Five Books of Mystery*"
JAMES = 'James, *The Enochian Evocation of Dr John Dee*'

# key: (title, text, source)
TERMS = {
    'heptarchy': ('Heptarchia (the Heptarchy)',
                  "Dee's system of seven angelic Kings and seven Princes, one pair for each day of the week, received "
                  'through Edward Kelley in 1582. Each pair governs its day; under them serve 42 ministers.',
                  f'{PETERSON}, Book 4 (PDF pp157-164)'),
    'hept_day': ('Heptarchic day',
                 'The day of one King and his Prince. Dee was never told when it begins; the app starts it at local '
                 'sunrise (worked out from NASA JPL data for your place and elevation), with local midnight as an '
                 'option in the sidebar.',
                 f'{PETERSON}, PDF p160 and p260 (app rule: sunrise)'),
    'king_prince': ('King and Prince',
                    'The two angels who govern a Heptarchic day: the Compendium says the King and Prince govern for '
                    'the whole day. The '
                    "King's planet is the planet of the weekday (Sun for Sunday, Moon for Monday, and so on).",
                    f'Dee, Compendium Heptarchiae Mysticae; {PETERSON}, Book 4 (PDF pp157-164)'),
    'realm': ('Realm',
              "What the day's King rules over, as he describes himself to Dee (for Sunday: wisdom, science and true "
              'nobility). The plain-English version is the app\'s own paraphrase.',
              f'{PETERSON}, Book 4'),
    'watches': ('The six parts (watches) of the day',
                '"The rest according to the six parts of the day": the time from one sunrise to the next is divided '
                'into six equal parts, so their length changes with the season. Six of the 42 ministers serve in '
                'each part.',
                f'{PETERSON}, PDF p160; Dee, Compendium Heptarchiae Mysticae'),
    'ministers': ('Ministers (the 42)',
                  'Each King has 42 ministers, six for each part of the day (and six more for Sunday as a whole). '
                  'Dee wrote each minister as a single letter: every letter is one angel.',
                  f'{JAMES}, App. A, Table of the 42 Ministers (PDF p194)'),
    'dee_james': ("Dee's letters and James's names",
                  "The app shows each group of ministers twice: as Dee's letters (one angel per letter) and as the "
                  "seven-letter names Geoffrey James forms by rotating them. Both are given because the sources "
                  'differ on how the names should be read.',
                  f'{PETERSON}, PDF pp156-157; {JAMES}, App. A p184 (PDF p194)'),
    'whole_day_six': ('Whole-day six (Sunday)',
                      "Six letters of Bobogel's ministers that serve through the whole of Sunday, used only on the "
                      '"Sabaoth day".', f'{PETERSON}, PDF pp156-157; Liber exercitii Heptarchici'),
    'ensign': ('Ensign of Creation',
               'A tablet proper to each King and Prince, made of tin and set at the seven angles of the Holy Seal '
               'in the Heptarchic working.', f'{PETERSON}, PDF p249, p259'),
    'holy_table': ('Holy Table',
                   'The table at which Dee and Kelley worked, with the Holy Seal (Sigillum Dei Aemeth) at its centre; '
                   'the Ensigns of Creation are set about the Seal.',
                   f'{PETERSON}, PDF p249, p259; esotericarchives.com, The Holy Table and Lamen'),
    'liber_scientiae': ('Liber Scientiae',
                        "Dee's Book of Knowledge: the 91 Parts of the Earth, their governing angels and the "
                        'twelve angelic Kings of the zodiac, each with a tribe of Israel and a quarter of the earth.',
                        f'{JAMES}, Book Four (PDF pp122-133)'),
    'zodiac_kings': ('Zodiac Kings',
                     'Twelve angelic Kings of Liber Scientiae, one for each sign. The app gives a body in a zodiacal '
                     "IAU constellation that sign's King; Ophiuchus and constellations off the zodiac get none (an "
                     'app rule). The Kings\' compass points follow James\'s table; Laycock gives different ones for '
                     'eight of them.', f'{JAMES}, App. A (PDF p196); {LAYCOCK}'),
    'parts_earth': ('Parts of the Earth',
                    'The 91 regions of the world known to Dee, each with a governing angel (its Governor), a number '
                    'of ministers and a zodiac King. The app finds the Part for your place by the nearest of its own '
                    'approximate region centres, so treat the match as a guide.',
                    f'{JAMES}, Book Four (PDF pp122-133); app gazetteer'),
    'aethyr': ('Aethyr (Aire)',
               'One of the thirty heavens or "airs" of Dee\'s later visions, from LIL (the first) to TEX (the '
               'thirtieth). Liber Scientiae places three of the Parts of the Earth in each (four in TEX).',
               f'{LAYCOCK}; {JAMES}, Book Four'),
    'tribe_face': ('Tribe and face',
                   'Each zodiac King of Liber Scientiae is paired with one of the twelve tribes of Israel and faces '
                   'a quarter of the earth (East, South-South-East and so on).', f'{JAMES}, Book Four table'),
    'enochian_letters': ('Enochian letters',
                         "The 21 letters of Dee's angelic alphabet (Un, Pa, Veh ...), from his table of 6 May 1583 "
                         '(Sloane MS 3188, f. 104). The "Enochian script" switch spells the screen in them; the words underneath stay English.',
                         f'British Library, Sloane MS 3188, f. 104; {LAYCOCK}'),
    'iau_zodiac': ('Sidereal zodiac of the IAU constellations',
                   'The app places each body in the real constellation behind it, using the official IAU boundaries '
                   '(Delporte 1930). The Sun crosses 13 of them along the ecliptic, of unequal size, Ophiuchus '
                   'included: there are no equal 30-degree signs and no ayanamsa.', 'IAU (Delporte 1930); app rule'),
    'ophiuchus': ('Ophiuchus',
                  'The Serpent-bearer, the thirteenth constellation the Sun passes through (late November to mid '
                  'December). Dee\'s twelve zodiac Kings have none for it, so a body there has no zodiac King.',
                  'IAU boundaries; app rule'),
    'off_zodiac': ('Off the zodiac',
                   'The Moon and planets can wander a little north or south of the ecliptic into constellations such '
                   'as Cetus, Orion or Sextans. The wheel names these and marks them in a different colour; they '
                   'have no zodiac King.', 'IAU boundaries; app rule'),
    'asc_mc': ('Ascendant and Midheaven',
               'The point of the ecliptic rising in the east at this moment (Ascendant, at 9 o\'clock on the wheel) '
               'and the point highest in the south (Midheaven, MC). Their constellations are shown like the planets\'.',
               'astronomy'),
    'topocentric': ('Seen from your place (topocentric)',
                    'The chart uses positions as seen from your spot on the Earth, not from its centre. This matters '
                    'most for the Moon, which can then lie in a different constellation near a boundary.',
                    'NASA JPL DE440s via Skyfield; checked against JPL Horizons'),
    'ingress': ('Entry (ingress)',
                'The moment a body crosses from one IAU constellation into the next. The calendar times these with '
                'NASA JPL data to within about half a minute of JPL Horizons for the Sun.', 'NASA JPL DE440s'),
    'markers': ('Moon phases and eclipses',
                "Astronomical moments shown for planning. The app's sources give no Heptarchic rule for them.",
                'NASA JPL DE440s'),
    'lmt': ('Local mean time (LMT)',
            'Clock time set by the Sun at your longitude, as before time zones. The app uses it when the Heptarchic '
            'day starts at midnight, and when there is no sunrise (polar day or night).', 'app rule'),
}

# ---------------------------------------------------------------- the names (glossary_names.csv)
NAMES_CSV = os.path.join(HERE, 'glossary_names.csv')
KIND_LABEL = {'heptarchic': 'Kings and Princes of the Heptarchy', 'zodiac': 'Zodiac Kings (Liber Scientiae)',
              'governor': 'Governors of the Parts of the Earth', 'aethyr': 'The thirty Aethyrs',
              'letter': 'Enochian letters'}


@st.cache_data(show_spinner=False)
def _names(mtime):
    try:
        d = pd.read_csv(NAMES_CSV, encoding='utf-8', dtype=str).fillna('')
    except Exception:
        return {}
    return {r['key']: (r['title'], r['text'], r['laycock_page'], r['kind']) for _, r in d.iterrows()}


def names():
    try:
        return _names(os.path.getmtime(NAMES_CSV))
    except OSError:
        return {}


def name_keys(name):
    """'Bobogel' -> ['n:Bobogel']; 'Baligon (= Carmara)' or 'Befafes (also Obelison)' -> both names; names that are
    not in the table are left out."""
    if not name:
        return []
    s = str(name).replace(')', '')
    parts = [s.split(' (')[0]] + [x.replace('=', '').replace('also', '').strip() for x in s.split(' (')[1:]]
    nm = names()
    return [k for k in ('n:' + x.strip() for x in parts if x.strip()) if k in nm]


def name_key(name):
    ks = name_keys(name)
    return ks[0] if ks else None


def known(key):
    return key in TERMS or key in names()


def title(key):
    return TERMS[key][0] if key in TERMS else names()[key][0]


def explain_md(key):
    if key in TERMS:
        t, text, src = TERMS[key]
        return f'**{t}**  \n{text}  \n\n<small>{src}</small>'
    t, text, page, _ = names()[key]
    cite = f'{LAYCOCK}, p. {page}' if page else ''
    return f'**{t}**  \n{text}' + (f'  \n\n<small>{cite}</small>' if cite else '')


# ---------------------------------------------------------------- the buttons
_POP_KEY = 'key' in inspect.signature(st.popover).parameters
_SEEN = '_gloss_page_seen'


def new_page():
    """Start a fresh register of the terms explained on this page (called by app.py at the start of every run)."""
    try:
        st.session_state[_SEEN] = set()
    except Exception:
        pass


def _seen():
    try:
        return st.session_state.get(_SEEN)
    except Exception:
        return None


def chips(keys, where, names_too=()):
    """A row of small buttons; each opens a short explanation. keys: TERMS keys; names_too: angelic names as shown
    (they are looked up in glossary_names.csv). where: a unique prefix for this row. A term already explained
    elsewhere on the page is left out."""
    ks = [k for k in keys if k in TERMS] + [k for n in names_too for k in name_keys(n)]
    seen = _seen()
    ks = [k for k in dict.fromkeys(ks) if seen is None or k not in seen]
    if seen is not None:
        seen.update(ks)
    if not ks:
        return
    try:
        row = st.container(horizontal=True, gap='small')
    except TypeError:                     # an older Streamlit: one under another
        row = st.container()
    with row:
        for k in ks:
            kw = dict(key=f'gl_{where}_{k}') if _POP_KEY else {}
            with st.popover(title(k), icon=':material/info:', **kw):
                st.markdown(explain_md(k), unsafe_allow_html=True)


def full_list():
    """Every term and name, for the About page."""
    st.markdown('**Terms**')
    for k, (t, text, src) in sorted(TERMS.items(), key=lambda kv: kv[1][0].lower()):
        st.markdown(f'**{t}**: {text} <small>({src})</small>', unsafe_allow_html=True)
    nm = names()
    for kind, label in KIND_LABEL.items():
        rows = sorted((v for v in nm.values() if v[3] == kind), key=lambda v: v[0].split()[-1].lower())
        if not rows:
            continue
        with st.expander(f'{label} ({len(rows)})'):
            for t, text, page, _ in rows:
                st.markdown(f'**{t}**: {text}' + (f' <small>(Laycock p. {page})</small>' if page else ''),
                            unsafe_allow_html=True)
    st.caption("Names checked against D. C. Laycock, The Complete Enochian Dictionary (revised edition 1994; Weiser "
               "2001), cited by page. The explanations are the app's own words.")
