"""Retail IQ visual layer; optional locally built React cloud hero."""
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

ROOT=Path(__file__).resolve().parents[1]
CLOUD=ROOT/"data"/"processed"/"cloud-ui"/"dist"/"index.html"

def apply_theme():
    st.markdown("""<style>
    .stApp {background:#f4f6fa;color:#17243c}
    [data-testid="stHeader"] {background:transparent !important; backdrop-filter:none !important}
    [data-testid="stSidebar"] {background:#152439}
    [data-testid="stSidebar"] :is(h1,h2,h3,p,label,small,span) {color:#edf3fb}
    [data-testid="stSidebarNav"] {display:none}
    /* Keep the collapse control visible but remove Streamlit's oversized top inset. */
    [data-testid="stSidebarHeader"] {padding: .45rem .65rem .2rem; min-height: 2.25rem}
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding-top: .5rem !important; padding-bottom: 1rem}
    [data-testid="stSidebar"] .block-container {padding-top: .5rem !important}
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap: .55rem}
    [data-testid="stSidebar"] h1 {padding-top: 0 !important; padding-bottom: 0 !important; margin: 0 !important; font-size: 1.55rem}
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {margin: 0}
    [data-testid="stSidebar"] [role="radiogroup"] label {min-height: 0}
    [data-testid="stSidebar"] [role="radiogroup"] {gap:3px}
    [data-testid="stSidebar"] [role="radiogroup"] label {padding:7px 9px;border-radius:8px;transition:background .18s ease}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#30465f}
    [data-testid="stSidebar"] [data-baseweb="select"] span {color:#17243c}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button, [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button * {color:#17243c !important}
            [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {background:#273d55 !important}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] :is(small,span,div):not(button *) {color:#edf3fb !important}
        [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapseButton"] * {opacity:1 !important; visibility:visible !important}
    [data-testid="stMainBlockContainer"], [data-testid="stMain"] .block-container {padding-top: 3.15rem !important;max-width:none;padding-left:1.5rem;padding-right:1.5rem}
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top:0 !important}
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding-top:0 !important}
    .project-heading {text-align:left;font-size:clamp(17px,2vw,29px);font-weight:700;line-height:1.2;color:#17243c;margin:0;padding:0 0 .3rem}
    .sidebar-brand {font-size:1rem;font-weight:700;line-height:1.3;color:#edf3fb;margin:0}
    [data-testid="stSidebar"] [role="radiogroup"] label {padding:3px 7px !important}
    [data-testid="stMain"] [data-testid="stVerticalBlock"] {gap:.65rem}
    [data-testid="stMetric"] {background:#fff;border:1px solid #dde5ee;border-radius:14px;padding:18px;box-shadow:0 3px 12px #142c4410;transition:transform .18s,box-shadow .18s}
    [data-testid="stMetric"]:hover {transform:translateY(-3px);box-shadow:0 8px 20px #142c441b}
    [data-testid="stPlotlyChart"] {background:white;border:1px solid #e1e7ef;border-radius:14px;padding:9px}
    [data-testid="stDataFrame"] {border-radius:10px}
    .stButton button,.stDownloadButton button {border-radius:9px;transition:transform .18s,box-shadow .18s}
    .stButton button:hover,.stDownloadButton button:hover {transform:translateY(-2px);box-shadow:0 5px 14px #274f6f22}
    h1,h2,h3 {letter-spacing:-.025em}
    .ri-hero {position:relative;overflow:hidden;isolation:isolate;min-height:228px;padding:30px 34px;border-radius:18px;background:linear-gradient(145deg,#172d51,#477fa3);color:white;margin-bottom:10px}
    .ri-hero:before,.ri-hero:after {content:"";position:absolute;z-index:-1;inset:-35%;pointer-events:none;background:radial-gradient(ellipse at 22% 65%,#dbeaff88 0%,transparent 29%),radial-gradient(ellipse at 72% 32%,#f7fbff72 0%,transparent 24%),radial-gradient(ellipse at 58% 77%,#e5f1ff55 0%,transparent 31%);animation:ri-drift 26s ease-in-out infinite alternate}
    .ri-hero:after {transform:scale(1.2);opacity:.6;animation-duration:38s;animation-direction:alternate-reverse}
    .ri-hero h2 {font-size:clamp(30px,4vw,53px);line-height:1.08;color:#fff;margin:12px 0;max-width:700px}
    .ri-hero p {color:#f0f5ff;max-width:590px;margin:0;font-size:15px}
    .ri-tag {font-size:11px;letter-spacing:.18em;font-weight:700;color:#d5ecff}
    .ri-hero:before,.ri-hero:after {animation:none !important}
    @keyframes ri-drift {from{transform:translate3d(-5%,0,0)}to{transform:translate3d(8%,4%,0)}}
    @media(prefers-reduced-motion:reduce) {.ri-hero:before,.ri-hero:after {animation:none} * {transition:none!important}}
    </style>""",unsafe_allow_html=True)

def hero():
    if CLOUD.is_file():
        components.html(CLOUD.read_text(encoding="utf-8"),height=270,scrolling=False)
    else:
        st.markdown("""<section class="ri-hero"><div class="ri-tag">BUSINESS ANALYTICS &nbsp; — &nbsp; INTELLIGENCE WORKSPACE</div><h2>Clarity above the noise.</h2><p>Turn every purchase into a clearer picture of your business. Explore sales, understand customers and discover your next opportunity.</p></section>""",unsafe_allow_html=True)
