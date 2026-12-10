
@import url('https://fonts.googleapis.com/css2?family=Great+Vibes&family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #ffffff !important;
    color: #111111 !important;
}

header, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* HEADINGS */

.main-title {
    font-size: clamp(48px, 9vw, 105px);
    font-weight: 900;
    letter-spacing: -5px;
    text-align: center;
    color: #111111 !important;
    line-height: 1.05;
    margin-top: 35px;
}

.calligraphy {
    font-family: 'Great Vibes', cursive;
    font-size: clamp(48px, 7vw, 72px);
    text-align: center;
    color: #222222 !important;
    margin-top: 5px;
}

.welcome {
    text-align: center;
    font-size: 13px;
    letter-spacing: 9px;
    font-weight: 700;
    color: #111111 !important;
}

.subtitle {
    text-align: center;
    color: #555555 !important;
    font-size: 12px;
    letter-spacing: 4px;
    margin-top: 20px;
}

.hero {
    background: #ffffff !important;
    border: 1px solid #dddddd;
    border-radius: 24px;
    padding: 40px 25px;
    text-align: center;
    margin: 25px 0;
    color: #111111 !important;
}

.section-title {
    font-size: 30px;
    font-weight: 900;
    letter-spacing: 2px;
    color: #111111 !important;
}

/* ALL BUTTONS */

.stButton > button,
.stButton > button p,
.stButton > button span,
.stButton > button div {
    background-color: #000000 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: #000000 !important;
}

.stButton > button {
    border-radius: 12px !important;
    min-height: 50px;
    font-weight: 800 !important;
    letter-spacing: 1px;
}

.stButton > button:hover,
.stButton > button:focus {
    background-color: #222222 !important;
    color: #ffffff !important;
}

/* TROOP NUMBER INPUTS */

div[data-testid="stNumberInput"] {
    background: #ffffff !important;
}

div[data-testid="stNumberInput"] input {
    color: #ffffff !important;
    background: #000000 !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    font-size: 24px !important;
    font-weight: 800 !important;
    border: 1px solid #777777 !important;
    border-radius: 10px !important;
    min-height: 52px;
}

div[data-testid="stNumberInput"] button {
    background: #222222 !important;
    color: #ffffff !important;
}

div[data-testid="stNumberInput"] button svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}

/* INPUT LABELS */

div[data-testid="stNumberInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stSelectbox"] label p,
div[data-testid="stTextInput"] label,
div[data-testid="stSlider"] label {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
    font-weight: 700 !important;
}

/* SELECTBOX */

div[data-testid="stSelectbox"] > div > div {
    background: #ffffff !important;
    color: #111111 !important;
}

div[data-testid="stSelectbox"] input,
div[data-testid="stSelectbox"] span {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
}

/* INFO BOX */

div[data-testid="stAlert"] {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    border-radius: 14px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] svg {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #f2f2f2 !important;
    padding: 20px;
    border: 1px solid #dddddd;
    border-radius: 16px;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] *,
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
    color: #111111 !important;
    -webkit-text-fill-color: #111111 !important;
}

/* PROGRESS BAR */

div[data-testid="stProgressBar"] > div {
    background: #dddddd !important;
    height: 14px;
    border-radius: 20px;
}

div[data-testid="stProgressBar"] > div > div {
    background: #222222 !important;
    border-radius: 20px;
}

/* GENERAL TEXT */

.stMarkdown,
.stMarkdown p,
.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4,
label,
.stCaption,
[data-testid="stCaptionContainer"] {
    color: #111111 !important;
}

/* DIVIDERS */

hr {
    border-color: #dddddd !important;
}

/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid #dddddd;
    border-radius: 12px;
}
</style>
