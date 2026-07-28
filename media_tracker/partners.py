"""Registry of media partner tabs in the invoice tracker.

Built from the tabs of the uploaded 2026 Invoice Tracker. Each entry carries
the exact worksheet name (including any stray leading space some tabs have),
the publication/company name and price note transcribed from that tab's own
header row, and a list of match aliases used to line up a Supernewsroom
publisher against the right tab.

The `aliases` lists are seeded only where we have real evidence (a domain or
name actually seen in Supernewsroom data, or an exact match to the tab's own
publication text). Most are intentionally sparse — a wrong auto-match would
silently file a campaign under the wrong partner, which is worse than no
match at all. Add aliases here as you confirm each partner's outlet
name/domain; unmatched campaigns are always reported, never guessed.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Partner:
    tab: str
    publication: str | None
    pic: str | None
    price_note: str | None
    aliases: tuple[str, ...] = ()
    # True for tabs that say "tracked in this external Google Drive folder"
    # instead of holding rows directly -- sync must not write into these.
    external: bool = False


PARTNERS: list[Partner] = [
    Partner("Tier1_Bernama", None, "JSAI DHANYAA LAAXMI NAIDU", "Rm 1K",
            aliases=("bernama", "bernama.com")),
    Partner("Tier1_DNA", "Digital News Asia", "Karamjit", "Rm 1.2K",
            aliases=("digital news asia", "digitalnewsasia.com", "dna")),
    Partner(" Tier1_The Edge", "The Edge Communications Sdn Bhd", "Kenny/Shafina(AEON)", "Rm 12K",
            aliases=("the edge", "theedgemarkets.com", "theedgemalaysia.com")),
    Partner("Tier1_TMR", "TMR MEDIA SDN BHD", "Eileen", "Rm 1K",
            aliases=("the malaysian reserve", "themalaysianreserve.com", "tmr")),
    Partner("Tier1_Media Mulia", "Media Mulia Sdn Bhd", "Eileen", "Rm 1K"),
    Partner("Tier 1_Sinar", "Media Mulia Sdn Bhd", "Eileen", "Rm 1K",
            aliases=("sinar harian", "sinarharian.com.my")),
    Partner("Tier 1_The Star", "Media Mulia Sdn Bhd", "Eileen", "Rm 1K",
            aliases=("the star", "thestar.com.my")),
    Partner("Tier1_NSTBHHM", None, None, "Rm 1K",
            aliases=("new straits times", "nst.com.my", "berita harian", "bharian.com.my", "harian metro")),
    Partner("Tier1_MediaWorks(MM)", "Media Works Sdn Bhd", "Nikkhil",
            "Rm1.5K (MM/SoyaCC)  Rm1K (Engear/CCN)"),
    Partner("TIER1_NanyangCP", None, None, None,
            aliases=("nanyang", "nanyang siang pau", "chinapress.com.my")),
    Partner("Absolute Fusion", "Absolute Fusion", "Ronny", "Rm 100"),
    Partner(" Ace Premier100CNHGHBTiFoodasia", "Ace Premier", "Adeline",
            "Rm150 except iFoodAsia(Rm100)", aliases=("ifoodasia",)),
    Partner("Amanz Media(RngttNextRiftAkzisT", "Amanz Media Sdn. Bhd.", "Ikhwan", None,
            aliases=("amanz",)),
    Partner("ANC", "METTREL MARKETING", "Carolynn", "Rm200", external=True),
    Partner("BacalahMPrebiu", "ZAIDI ISHAM ISMAIL", "Zaidi", "Rm200 (Bacalah: Rm200)",
            aliases=("prebiu",)),
    Partner("BusinessN LatestM", "Asir Husain Kazi Mahmood", "Kazi", "LM: Rm100 / BN: Rm150"),
    Partner("BusinessTLive@PC", "Reach Publishing", "Nurainul / Afiqah", "Rm250 (Both BT & Live@PC)",
            aliases=("business today", "businesstoday.com.my", "liveatpc.com")),
    Partner("CilisosSoscili", "Cilisos Media", "Nabihah/Wesley", "Rm200",
            aliases=("cilisos", "cilisos.my")),
    Partner("CitizensJ", "CJMedia", "Gana", "Rm150",
            aliases=("citizens journal", "cj.my")),
    Partner("DagangN", "Johardy Ibrahim", "Johardy", "Rm200",
            aliases=("dagang news", "dagangnews.com")),
    Partner("Disruptr", "Disruptr Communications", "Raj", "Rm500"),
    Partner("ExchangeAsia", "Magnate Media Sdn.Bhd.", "Olivia", "Rm125"),
    Partner("Edisi9", "Serata Cakra Resources", "Lukman", "Rm150"),
    Partner("GayaTAkses", "Media MNC Nusantara", "Furqaan", "Rm100"),
    Partner("GIT Media(GITVokal)", "GIT Media", "Mr.Wan", "Rm100"),
    Partner("Harian Teknologi", "Harian Teknologi", "Mohd. Shahrul", "Rm100",
            aliases=("hteknologi.com",)),
    Partner("Infomed", "Infomed", "Carolynn", "Rm500", external=True),
    Partner("KITAReporters", "Amanie Media", "Sabrina", "Rm200"),
    Partner("LNA", "Amanie Media", "Sabrina", "Rm200"),
    Partner("Marketing", "SLEDGEHAMMER COMMUNICATIONS", "Vishnu", "Rm200",
            aliases=("marketing magazine", "marketingmagazine.com.my")),
    Partner("MalaysianB", "Amanie Media", "Sabrina", "Rm200",
            aliases=("malaysian business", "malaysian-business.com")),
    Partner("MalaysiaNews Tv", "MNT Media Resources", "Nurul", "RM150"),
    Partner("Medialah", "Medialah", "Afiqah", "Rm100"),
    Partner("MoneyCompass", "Money Compass Media", "Keane", "Rm150",
            aliases=("money compass", "moneycompass.com.my")),
    Partner("OhsemLifeisOhsemGameTech", "Ohsem Creative", "Kamarul", "Rm100",
            aliases=("ohsem.me",)),
    Partner("Prezcom", "Lintaq Digital Sdn. Bhd.", "Atikah", "Rm100"),
    Partner("RHA Media", "RHA Media Sdn. Bhd.", "Nadhira", "Rm150"),
    Partner("Refleks", "Super Refleks Sdn. Bhd", "Ludfi", "Rm 150"),
    Partner("SelanagorkiniSelangorJ", "METTREL MARKETING", "Carolynn", "Rm270", external=True),
    Partner("SiakapKeliStoly", "SIAKAP KELI SDN BHD", "Rahman", "Rm 400"),
    Partner("Sports Diva", "Sports Diva", "Alexander", "Rm 100"),
    Partner("SuaraMerdeka", "Riches 99 Resources", "Atikah", "Rm 150"),
    Partner("Techmonquay", "Techmonquay", "Raaj", "Rm 200",
            aliases=("techmonquay.com",)),
    Partner("The Capital Post", "Techmonquay", "Raaj", "Rm 200"),
    Partner("Temasek Post", "Techmonquay", "Raaj", "Rm 200"),
    Partner("TheVibes", "Artemiz Strategic Advisory", "Barany", "Rm 800",
            aliases=("the vibes", "thevibes.com")),
    Partner("TimChew", "Timchew.net", "Tim Chew", "Rm 200",
            aliases=("timchew.net",)),
    Partner("WargaBizLife", "Wavelength Media", "John Diew", "Rm150"),
    Partner("Wavelength(TCNLTMET)", "Wavelength Media", "John Diew", "Rm150"),
    Partner("WeeklyEcho", "Weekly Echo", "Shanti", "Rm 200"),
    Partner("WK", "Headline Media Sdn Bhd", "Jin Wen", "Free"),
    Partner("Xpanzer Advertising and Marketi", "Xpanzer Advertising and Marketing", "Kelvin Kan",
            "Mobile F-Rm100 / Mobile F-Rm100 / Mdroid-Rm200", aliases=("mdroid", "mdroid.my")),
    Partner("YellowB", "126 Ventures PLT", "CK Wong", "Rm100",
            aliases=("yellow bees", "yellowbees.com.my")),
]

# Internal cost logs, not tied to a Supernewsroom media placement -- never a
# sync target.
EXCLUDED_TABS = frozenset({"Translators", "Writers"})


def by_tab(tab: str) -> Partner | None:
    for p in PARTNERS:
        if p.tab == tab:
            return p
    return None


def find_match(publisher_name: str, publisher_url: str = "") -> Partner | None:
    """Best-effort match of a Supernewsroom publisher to a tracker tab.

    Matches on (in order): exact/substring against the tab's publication
    name, or against any alias, using the publisher name and, if given, the
    publisher's URL/domain. Returns None -- never a guess -- when nothing
    lines up confidently.
    """
    needle_name = (publisher_name or "").strip().lower()
    needle_url = (publisher_url or "").strip().lower()
    if not needle_name and not needle_url:
        return None

    for p in PARTNERS:
        # Deliberately excludes the bare tab name: tab labels are often
        # generic single words (e.g. "Marketing", "Refleks") that can be a
        # substring of an unrelated publisher's actual name, which would
        # cause a silent, wrong auto-match. Only the transcribed publication
        # name and explicitly curated aliases are used.
        candidates = []
        if p.publication:
            candidates.append(p.publication.strip().lower())
        candidates.extend(a.lower() for a in p.aliases)
        for c in candidates:
            if not c:
                continue
            if needle_name and (c in needle_name or needle_name in c):
                return p
            if needle_url and c in needle_url:
                return p
    return None
