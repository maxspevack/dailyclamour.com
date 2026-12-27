# --- 1. Feeds (Sources) ---
# This list, and SOURCE_SECTIONS in section 5, are the Vanilla demo's
# (fishwrap demo/masthead.toml: [feeds] and [source_sections]). The Vanilla is
# this paper's dev edition: it builds fishwrap's main branch every day, and this
# paper builds a released image. Change a feed there first, then here.
# `make feeds-check` reports any difference. See OPERATIONS.md §7.
FEEDS = [
    "http://feed.androidauthority.com/",
    "https://9to5google.com/feed/",
    "https://aws.amazon.com/blogs/machine-learning/feed/",
    "https://babylonbee.com/feed",
    "https://blogs.nvidia.com/feed/",
    "https://cms.zerohedge.com/fullrss2.xml",
    "https://deadline.com/feed",
    "https://deepmind.google/blog/rss.xml",
    "https://defector.com/feed",
    "https://feeds.arstechnica.com/arstechnica/index",
    "https://feeds.bbci.co.uk/news/world/rss.xml",
    "https://feeds.feedburner.com/TheHackersNews",
    "https://feeds.feedburner.com/americanthinker_articles",
    "https://feeds.feedburner.com/americanthinker_blog",
    "https://feeds.feedburner.com/breitbart",
    "https://feeds.feedburner.com/foxnews/latest",
    "https://feeds.foxnews.com/foxnews/politics",
    "https://feeds.npr.org/1001/rss.xml",
    "https://feeds.npr.org/1014/rss.xml",
    "https://freebeacon.com/feed/",
    "https://googleprojectzero.blogspot.com/feeds/posts/default",
    "https://hotair.com/feed",
    "https://huggingface.co/blog/feed.xml",
    "https://instapundit.com/feed",
    "https://justthenews.com/rss.xml",
    "https://krebsonsecurity.com/feed/",
    "https://lastweekin.ai/feed",
    "https://legalinsurrection.com/feed/",
    "https://lifehacker.com/rss",
    "https://lwn.net/headlines/full_text?key=6804e49d958d5519",
    "https://machinelearningmastery.com/feed/",
    "https://mashable.com/feed",
    "https://notthebee.com/feed",
    "https://nypost.com/opinion/feed/",
    "https://nypost.com/politics/feed/",
    "https://openai.com/blog/rss.xml",
    "https://openai.com/news/rss.xml",
    "https://pagesix.com/feed/",
    "https://pitchfork.com/feed/rss",
    "https://pjmedia.com/feed",
    "https://rantingly.com/feed/",
    "https://reason.com/category/politics/feed/",
    "https://reason.com/latest/feed/",
    "https://redstate.com/feed/",
    "https://research.checkpoint.com/feed/",
    "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
    "https://securelist.com/feed/",
    "https://securityaffairs.co/wordpress/feed",
    "https://simonwillison.net/atom/entries/",
    "https://spectator.org/feed",
    "https://sports.yahoo.com/college-football/rss/",
    "https://sports.yahoo.com/nfl/rss/",
    "https://sports.yahoo.com/rss/",
    "https://techcrunch.com/feed/",
    "https://theconservativetreehouse.com/feed",
    "https://thegatewaypundit.com/feed",
    "https://thepostmillennial.com/index.rss",
    "https://therecord.media/feed",
    "https://towardsdatascience.com/feed",
    "https://townhall.com/feed",
    "https://twitchy.com/feed",
    "https://unit42.paloaltonetworks.com/feed/",
    "https://variety.com/feed",
    "https://www.aljazeera.com/xml/rss/all.xml",
    "https://www.androidpolice.com/feed/",
    "https://www.axios.com/feeds/feed.rss?format=xml&categories=politics",
    "https://www.bleepingcomputer.com/feed/",
    "https://www.cbssports.com/rss/headlines/",
    "https://www.cisa.gov/uscert/ncas/alerts.xml",
    "https://www.cisa.gov/uscert/ncas/current-activity.xml",
    "https://www.crowdstrike.com/blog/feed/",
    "https://www.darkreading.com/rss.xml",
    "https://www.engadget.com/rss.xml",
    "https://www.gamingonlinux.com/article_rss.php",
    "https://www.helpnetsecurity.com/feed/",
    "https://www.hollywoodreporter.com/c/movies/feed/",
    "https://www.microsoft.com/security/blog/feed/",
    "https://www.natesilver.net/feed",
    "https://www.polygon.com/rss/index.xml",
    "https://www.realclearpolitics.com/index.xml",
    "https://www.revolver.news/feed/",
    "https://www.rollingstone.com/feed",
    "https://www.theverge.com/rss/index.xml",
    "https://www.troyhunt.com/rss/",
    "https://www.wired.com/feed/rss",
]

import os
# Get the directory of the current config file
CONFIG_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- 2. File Paths ---
DATABASE_URL = f"sqlite:///{os.path.join(CONFIG_BASE_DIR, 'data/newsroom.db')}"
ARTICLES_DB_FILE = os.path.join(CONFIG_BASE_DIR, 'data/articles_db.json')
RUN_SHEET_FILE = os.path.join(CONFIG_BASE_DIR, 'data/run_sheet.json')
ENHANCED_ISSUE_FILE = os.path.join(CONFIG_BASE_DIR, 'data/enhanced_issue.json')
STATS_FILE = os.path.join(CONFIG_BASE_DIR, 'data/publication_stats.json')
LATEST_HTML_FILE = os.path.join(CONFIG_BASE_DIR, 'output/index.html')
LATEST_PDF_FILE = os.path.join(CONFIG_BASE_DIR, 'output/edition.pdf')

# --- 3. Pipeline Settings ---
TIMEZONE = "America/Los_Angeles"
FOUNDING_DATE = "2025-12-07"
THEME = os.path.join(CONFIG_BASE_DIR, "themes", "vintage")
MAX_ARTICLE_LENGTH = 15000
EXPIRATION_HOURS = 24
USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36'

# --- 4. Editor Settings ---
EDITION_SIZE = {
    'news': 25,
    'sports': 25,
    'tech': 15,
    'culture': 15 
}

MIN_SECTION_SCORES = { # Minimum impact_score to be included in the edition, per section
    'news': 7500,
    'sports': 3000,
    'tech': 2000,
    'culture': 2000 
}

# --- 5. Source Affinity (Soft Defaults) ---
SOURCE_SECTIONS = {
    # --- Sports ---
    'cbssports.com': 'sports',
    'defector.com': 'sports',
    'sports.yahoo.com': 'sports',
    
    # --- Tech ---
    '9to5google.com': 'tech',
    'androidauthority.com': 'tech',
    'androidpolice.com': 'tech',
    'arstechnica.com': 'tech',
    'aws.amazon.com': 'tech',
    'bleepingcomputer.com': 'tech',
    'blogs.nvidia.com': 'tech',
    'checkpoint.com': 'tech',
    'cisa.gov': 'tech',
    'crowdstrike.com': 'tech',
    'darkreading.com': 'tech',
    'deepmind.google': 'tech',
    'engadget.com': 'tech',
    'gamingonlinux.com': 'tech',
    'googleprojectzero': 'tech',
    'helpnetsecurity.com': 'tech',
    'huggingface.co': 'tech',
    'krebsonsecurity.com': 'tech',
    'lastweekin.ai': 'tech',
    'lwn.net': 'tech',
    'machinelearningmastery.com': 'tech',
    'openai.com': 'tech',
    'paloaltonetworks.com': 'tech',
    'polygon.com': 'tech',
    'securelist.com': 'tech',
    'securityaffairs.co': 'tech',
    'simonwillison.net': 'tech',
    'techcrunch.com': 'tech',
    'therecord.media': 'tech',
    'theverge.com': 'tech',
    'towardsdatascience.com': 'tech',
    'troyhunt.com': 'tech',
    'wired.com': 'tech',
    
    # --- Culture ---
    'deadline.com': 'culture',
    'hollywoodreporter.com': 'culture',
    'lifehacker.com': 'culture',
    'mashable.com': 'culture',
    'pagesix.com': 'culture',
    'pitchfork.com': 'culture',
    'rollingstone.com': 'culture',
    'variety.com': 'culture',
    
    # --- News (Politics, Policy, General) ---
    'aljazeera.com': 'news',
    'americanthinker': 'news',
    'axios': 'news',
    'babylonbee': 'news',
    'bbci.co.uk': 'news',
    'breitbart': 'news',
    'foxnews': 'news',
    'freebeacon': 'news',
    'gatewaypundit': 'news',
    'hotair': 'news',
    'instapundit': 'news',
    'justthenews': 'news',
    'legalinsurrection': 'news',
    'natesilver.net': 'news',
    'notthebee': 'news',
    'npr': 'news',
    'nypost': 'news',
    'nytimes.com': 'news',
    'pjmedia': 'news',
    'rantingly': 'news',
    'realclearpolitics': 'news',
    'reason.com': 'news',
    'redstate': 'news',
    'revolver.news': 'news',
    'spectator.org': 'news',
    'theconservativetreehouse': 'news',
    'thepostmillennial': 'news',
    'townhall': 'news',
    'twitchy': 'news',
    'zerohedge': 'news'
}

# --- 6. Classification Keywords ---
KEYWORDS = {
    'news': [
        'government', 'policy', 'law', 'court', 'crime', 'police', 'protest', 'scandal',
        'biden', 'trump', 'congress', 'senate', 'house', 'democrat', 'republican', 'gop',
        'election', 'vote', 'campaign', 'poll', 'candidate', 'ballot', 'debate',
        'war', 'military', 'ukraine', 'russia', 'israel', 'gaza', 'china', 'iran', 'conflict',
        'economy', 'inflation', 'market', 'stock', 'bank', 'finance', 'trade', 'tariff', 'tax',
        'border', 'immigration', 'migrant', 'illegal', 'alien', 'deported', 'arrested',
        'judge', 'ruling', 'scotus', 'doj', 'fbi', 'cia', 'investigation',
        'mayor', 'mayoral', 'governor', 'state'
    ],
    'sports': [
        'nfl', 'nba', 'mlb', 'nhl', 'cfb', 'football', 'basketball', 'baseball', 'hockey', 'soccer',
        'team', 'coach', 'player', 'athlete', 'roster', 'standings', 'rankings', 'stats',
        'championship', 'tournament', 'playoff', 'final', 'medal', 'trophy', 'cup',
        'draft', 'trade', 'contract', 'signing', 'transfer', 'portal',
        'formula 1', 'racing', 'driver', 'grand prix', 'f1',
        'olympic', 'wrestle', 'ufc', 'boxing', 'fifa', 'uefa'
    ],
    'tech': [
        'technology', 'tech', 'software', 'hardware', 'code', 'programming', 'developer',
        'ai', 'artificial intelligence', 'chatgpt', 'llm', 'model', 'machine learning',
        'crypto', 'bitcoin', 'ethereum', 'blockchain', 'wallet', 'gemini', 'fedora',
        'security', 'hacker', 'exploit', 'vulnerability', 'breach', 'privacy', 'cyber',
        'startup', 'venture', 'funding', 'ipo', 'acquisition', 'merger',
        'google', 'apple', 'microsoft', 'amazon', 'meta', 'facebook', 'twitter', 'x.com', 'tesla',
        'linux', 'open source', 'kernel', 'browser', 'app', 'device', 'chip', 'semiconductor'
    ],
    'culture': [
        'movie', 'film', 'cinema', 'theatre', 'director', 'actor', 'actress', 'cast',
        'tv', 'series', 'show', 'episode', 'streaming', 'netflix', 'hbo', 'disney', 'hulu',
        'music', 'album', 'song', 'artist', 'band', 'concert', 'tour', 'grammy',
        'celebrity', 'fame', 'gossip', 'rumor', 'scandal', 'fashion', 'trend', 'style',
        'book', 'novel', 'author', 'writing', 'publishing',
        'review', 'interview', 'opinion', 'commentary', 'culture', 'society'
    ]
}

# --- 6. Scoring Settings ---
BOOST_UNIT_VALUE = 500 # Points per boost unit
FUZZY_BOOST_MULTIPLIER = 2 # Multiplier for fuzzy match boosts (2 * 500 = 1000)

SCORING_PROFILES = {
    'dynamic': {'base_boosts': 0,  'score_weight': 1.0, 'comment_weight': 2.0},
    'static':  {'base_boosts': 13, 'score_weight': 0,   'comment_weight': 0}, # 13 * 500 = 6500 baseline
}

# --- 7. Editorial Policies ---
EDITORIAL_POLICIES = [
    # Source Boosts
    {'type': 'source_boost', 'match': 'defector.com', 'boosts': 3},
    {'type': 'source_boost', 'match': 'lwn.net', 'boosts': 1},
    
    # Topic/Content Boosts (Sports)
    {'type': 'keyword_boost', 'phrases': ["49ers"], 'boosts': 1},
    {'type': 'keyword_boost', 'phrases': ["NFL"], 'boosts': 1},
    {'type': 'keyword_boost', 'phrases': ["Playoff", "Playoffs"], 'boosts': 1},
    {'type': 'content_boost', 'phrases': ["Drew Magary"], 'boosts': 1},
    
    # Political Figures (+1)
    {'type': 'keyword_boost', 'phrases': [
        "Trump", "Biden", "Rubio", "Leavitt", 
        "Carlson", "Musk"
    ], 'boosts': 1},

    # Political Topics (+1)
    {'type': 'keyword_boost', 'phrases': [
        "GOP", "Epstein", "Election", "Supreme Court", 
        "Executive Order", "White House", "DOGE", "Midterm"
    ], 'boosts': 1},

    # Global Affairs & Policy (+1)
    {'type': 'keyword_boost', 'phrases': [
        "Immigration", "Border", "Israel", "Ukraine", "Russia", "MAGA"
    ], 'boosts': 1},

    # Economics (+1)
    {'type': 'keyword_boost', 'phrases': [
        "Economy", "Tariff", "Inflation"
    ], 'boosts': 1},
    
    # Penalties
    {'type': 'keyword_penalty', 'phrases': [
        "open thread", 
        "join me in donating to reason", 
        "today in supreme court history",
        "weekend wrapup",
        "[video]", "watch:", "video:", "(video)", "vid:", "watch --",
        "new comment by", "cardi b", "50% off", "luxury gifts for women",
        "crossword", "security updates for"
    ], 'boosts': -20},
    
    {'type': 'domain_penalty', 'domains': [
        'youtube.com', 'youtu.be', 'vimeo.com', 'bitchute.com', 'rumble.com'
    ], 'boosts': -10},
]

# --- 8. Printer Settings ---
SECTIONS = [
    {'id': 'news', 'title': 'Beat', 'description': 'Scoops, Scandals, & Scoundrels'},
    {'id': 'sports', 'title': 'Turf', 'description': 'The Toy Department'},
    {'id': 'tech', 'title': 'Atom', 'description': 'Indistinguishable From Magic'},
    {'id': 'culture', 'title': 'Gala', 'description': 'Bread & Circuses'}
]

# --- 9. Visual Formatting Thresholds ---
# Maps User Terms to Scores:
# "Lead" -> CSS .feature (Big, span 2 columns)
# "Feature" -> CSS .standard (Normal card with excerpt)
# "Standard" -> CSS .compact (Small, list item)
VISUAL_THRESHOLDS = {
    'news':    {'lead': 9000,  'feature': 8000},
    'tech':    {'lead': 9000,  'feature': 8000},
    'culture': {'lead': 9000,  'feature': 8000},
    'sports':  {'lead': 15000, 'feature': 10000}
}