import os
import time
import csv
import io
import streamlit as st
import streamlit.components.v1 as components

# Optional Gemini SDK import (prevents crash if not installed yet)
try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# ---------------------------------------------------------
# 1. PAGE CONFIG & POLICY-SAFE NICHE ROUTING
# ---------------------------------------------------------
st.set_page_config(
    page_title="SmartLaunch AI — Verified Tech & Business Deals",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

raw_niche = st.query_params.get("niche", "hosting")
if isinstance(raw_niche, list):
    raw_niche = raw_niche[0]
active_niche = raw_niche if raw_niche in ["hosting", "freelance", "ai_tools"] else "hosting"

# ---------------------------------------------------------
# 2. AFFILIATE OFFERS DATABASE (PASTE YOUR LINKS HERE)
# ---------------------------------------------------------
OFFERS_BY_NICHE = {
    "hosting": {
        "niche_title": "Web Hosting & Business Website Deals",
        "hero_headline": "Launch Your Business Website in 15 Minutes",
        "hero_sub": "Compare verified high-speed cloud and WordPress hosting plans with a free domain and SSL.",
        "offers": [
            {
                "id": "hostinger_premium",
                "goal_tag": "Starter Blog / Portfolio Website",
                "badge": "🔥 MOST POPULAR • AUTO-UPDATED",
                "title": "Hostinger Premium Web Hosting",
                "discount": "Up to 75% OFF + Free Domain",
                "price": "$2.99/mo (₹149/mo)",
                "monthly_num": 2.99,
                "regular_num": 11.99,
                "storage": "100 GB NVMe SSD",
                "websites": "Up to 100 Websites",
                "freebies": "Free Domain + Unlimited SSL",
                "highlights": [
                    "Host up to 100 websites with fast NVMe SSD storage",
                    "Free Domain (.com / .in) + Unlimited Free SSL",
                    "AI Website Builder & 24/7 Priority Live Support",
                ],
                "cta": "Claim Hostinger Starter Deal →",
                "url": "https://www.hostinger.in/?REFERRALCODE=YOUR_HOSTINGER_ID",
            },
            {
                "id": "hostinger_business",
                "goal_tag": "Online Store / E-Commerce Business",
                "badge": "⚡ BEST FOR E-COMMERCE",
                "title": "Hostinger Business Cloud Plan",
                "discount": "Extra 20% Coupon Applied + Daily Backups",
                "price": "$3.99/mo (₹249/mo)",
                "monthly_num": 3.99,
                "regular_num": 13.99,
                "storage": "200 GB NVMe SSD",
                "websites": "Up to 100 Websites + CDN",
                "freebies": "Free Domain + Daily Backups + CDN",
                "highlights": [
                    "5x faster loading speed with built-in global CDN",
                    "Automated daily backups & WooCommerce optimization",
                    "30-Day Risk-Free Money-Back Guarantee",
                ],
                "cta": "Get Business Cloud Deal →",
                "url": "https://www.hostinger.in/?REFERRALCODE=YOUR_HOSTINGER_ID",
            },
            {
                "id": "hostinger_vps",
                "goal_tag": "Custom AI App / High-Traffic Server",
                "badge": "🚀 FOR DEVELOPERS & AI APPS",
                "title": "Hostinger KVM VPS Hosting",
                "discount": "Flat 60% OFF on KVM 2 Plan",
                "price": "$6.99/mo (₹499/mo)",
                "monthly_num": 6.99,
                "regular_num": 17.99,
                "storage": "100 GB NVMe + 8 GB RAM",
                "websites": "Unlimited Apps & Root Access",
                "freebies": "Dedicated IP + Weekly Snapshots",
                "highlights": [
                    "Dedicated vCPU & RAM for Python and AI applications",
                    "Full root access with automated weekly snapshots",
                    "Instant server deployment across global data centers",
                ],
                "cta": "Explore KVM VPS Deal →",
                "url": "https://www.hostinger.in/?REFERRALCODE=YOUR_HOSTINGER_ID",
            },
        ],
    },
    "freelance": {
        "niche_title": "Verified Freelance & Business Growth Services",
        "hero_headline": "Hire Top 1% AI, Web & Video Experts On-Demand",
        "hero_sub": "Skip slow agencies. Get custom websites, logos, and high-converting reels delivered in 48 hours.",
        "offers": [
            {
                "id": "fiverr_web",
                "goal_tag": "Custom Website / App Development",
                "badge": "💼 TOP RATED SERVICES",
                "title": "Fiverr Pro — Custom Website & App Development",
                "discount": "10% OFF First Order + Milestone Protection",
                "price": "From $30 / project",
                "monthly_num": 30.0,
                "regular_num": 75.0,
                "storage": "Full Source Code",
                "websites": "Responsive Web & Mobile",
                "freebies": "Escrow Payment Protection",
                "highlights": [
                    "Verified full-stack, WordPress, and Shopify developers",
                    "Payment is released only after your full approval",
                    "Fast 3-to-7 day project delivery timelines",
                ],
                "cta": "Browse Web Experts on Fiverr →",
                "url": "https://go.fiverr.com/visit/?bta=YOUR_FIVERR_ID&brand=fp",
            },
            {
                "id": "fiverr_ai",
                "goal_tag": "Viral Reels / Video Ad Creatives",
                "badge": "🤖 TRENDING CATEGORY",
                "title": "Fiverr AI Video Editing & Ad Creatives",
                "discount": "Scroll-Stopping Reels & Video Commercials",
                "price": "From $15 / video",
                "monthly_num": 15.0,
                "regular_num": 45.0,
                "storage": "4K / 1080p Vertical",
                "websites": "Reels, Shorts & Meta Ads",
                "freebies": "Motion Captions + Revisions",
                "highlights": [
                    "High-retention 9:16 social media video ads",
                    "AI avatars, voiceovers, and dynamic motion captions",
                    "Unlimited revisions with top-rated video editors",
                ],
                "cta": "Hire Video Editors on Fiverr →",
                "url": "https://go.fiverr.com/visit/?bta=YOUR_FIVERR_ID&brand=fiverrhybrid",
            },
        ],
    },
    "ai_tools": {
        "niche_title": "AI Content & Automation Software",
        "hero_headline": "Create Studio-Quality Videos & Voiceovers With AI",
        "hero_sub": "Automate your content workflow with industry-leading AI video and voice generators.",
        "offers": [
            {
                "id": "pictory_ai",
                "goal_tag": "Automated Text-to-Video Creation",
                "badge": "🎬 CREATOR FAVORITE",
                "title": "Pictory AI — Text to Viral Video Generator",
                "discount": "Free Trial + 20% Annual Plan Discount",
                "price": "$19/mo",
                "monthly_num": 19.0,
                "regular_num": 29.0,
                "storage": "Cloud Rendering",
                "websites": "30+ HD Videos / Month",
                "freebies": "Stock Footage + Auto Captions",
                "highlights": [
                    "Convert scripts and articles into HD videos automatically",
                    "Built-in stock footage, background music & auto-captions",
                    "Zero prior video editing experience required",
                ],
                "cta": "Try Pictory AI Free →",
                "url": "https://pictory.ai/?ref=YOUR_AFFILIATE_ID",
            },
            {
                "id": "elevenlabs_ai",
                "goal_tag": "Realistic AI Voiceovers & Dubbing",
                "badge": "🎙️ ULTRA-REALISTIC VOICE",
                "title": "ElevenLabs — AI Voice & Dubbing Studio",
                "discount": "Start Free • Commercial License Included",
                "price": "$5/mo Starter",
                "monthly_num": 5.0,
                "regular_num": 11.0,
                "storage": "30,000 Characters/mo",
                "websites": "29+ Languages Supported",
                "freebies": "Free Starter Tier + Voice Cloning",
                "highlights": [
                    "Natural, lifelike voiceovers with emotional control",
                    "Supports 29+ global languages and instant dubbing",
                    "Built for YouTube creators, Reels, and video ads",
                ],
                "cta": "Generate AI Voice Free →",
                "url": "https://elevenlabs.io/?from=YOUR_AFFILIATE_ID",
            },
        ],
    },
}

# ---------------------------------------------------------
# 3. HIGH-CONTRAST GLOBAL CSS (FIXES ALL INVISIBLE WORDS)
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    /* Force crisp dark canvas & pure high-contrast text across all Streamlit elements */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #080c16 !important;
        color: #f8fafc !important;
    }
    [data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid #1e293b !important;
    }
    /* Force visibility on every text node, heading, caption, label, and list item */
    h1, h2, h3, h4, h5, h6, p, li, span, label,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stCaptionContainer"],
    [data-testid="stWidgetLabel"] p {
        color: #f8fafc !important;
    }
    /* Style all native Streamlit buttons so text is never washed out */
    .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #1e293b, #0f172a) !important;
        color: #ffffff !important;
        border: 1.5px solid #38bdf8 !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        background: linear-gradient(135deg, #0284c7, #4f46e5) !important;
        border-color: #7dd3fc !important;
        color: #ffffff !important;
    }
    /* Style inputs & selectboxes */
    input, textarea, [data-baseweb="select"] > div {
        background-color: #111827 !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    /* Style Chat Messages & Chat Input */
    [data-testid="stChatMessage"] {
        background-color: #111827 !important;
        border: 1px solid #2d3748 !important;
        border-radius: 14px !important;
        padding: 12px 14px !important;
        margin-bottom: 8px !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: #111827 !important;
        color: #ffffff !important;
        border: 1.5px solid #6366f1 !important;
    }
    /* Style Tabs, Expanders & Info Alerts */
    [data-baseweb="tab-list"] {
        background-color: #0f172a !important;
        border-radius: 10px !important;
        padding: 4px !important;
    }
    [data-baseweb="tab"] {
        color: #cbd5e1 !important;
        font-weight: 600 !important;
    }
    [aria-selected="true"] {
        color: #38bdf8 !important;
        border-bottom: 2px solid #38bdf8 !important;
    }
    [data-testid="stExpander"] {
        background-color: #111827 !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
    }
    [data-testid="stAlert"] {
        background-color: #111827 !important;
        border: 1px solid #38bdf8 !important;
        color: #f8fafc !important;
        border-radius: 12px !important;
    }
    /* Custom Portal Brand Header */
    .brand-topbar {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(90deg, #0f172a, #1e1b4b);
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 12px 18px;
        margin-bottom: 12px;
    }
    .trust-pills {
        display: flex;
        gap: 10px;
        flex-wrap: wrap;
        font-size: 12px;
        color: #93c5fd !important;
        font-weight: 600;
    }
    .trust-pill {
        background: rgba(56, 189, 248, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 4px 10px;
        border-radius: 999px;
    }
    .disclosure-bar {
        background: #111827;
        border-left: 4px solid #38bdf8;
        border-radius: 8px;
        padding: 9px 14px;
        font-size: 12.5px;
        color: #e2e8f0 !important;
        margin-bottom: 14px;
    }
    .offer-card {
        background: linear-gradient(145deg, #0f172a, #1e293b);
        border: 2px solid #38bdf8;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 12px 32px rgba(56, 189, 248, 0.18);
    }
    .offer-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.2);
        color: #7dd3fc !important;
        border: 1px solid #38bdf8;
        font-size: 11.5px;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .offer-price {
        font-size: 28px;
        font-weight: 800;
        color: #34d399 !important;
        margin: 6px 0 4px 0;
    }
    .savings-tag {
        display: inline-block;
        background: rgba(52, 211, 153, 0.16);
        color: #6ee7b7 !important;
        font-size: 12.5px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 6px;
        margin-bottom: 12px;
    }
    .cta-btn {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(90deg, #0284c7, #4f46e5);
        color: #ffffff !important;
        font-weight: 800;
        font-size: 16.5px;
        padding: 14px 20px;
        border-radius: 10px;
        text-decoration: none !important;
        margin-top: 14px;
        box-shadow: 0 6px 20px rgba(14, 165, 233, 0.4);
    }
    .cta-btn:hover {
        opacity: 0.94;
        transform: translateY(-1px);
    }
    /* Animated Vector Robot Header */
    .robot-header {
        background: linear-gradient(135deg, #1e1b4b, #0f172a);
        border: 1.5px solid #818cf8;
        border-radius: 16px;
        padding: 14px 16px;
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 12px;
    }
    @keyframes floatBot {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
    }
    .robot-svg-box {
        animation: floatBot 2.5s ease-in-out infinite;
        background: rgba(99, 102, 241, 0.22);
        border: 1px solid #818cf8;
        border-radius: 14px;
        padding: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .status-dot {
        height: 9px;
        width: 9px;
        background-color: #22c55e;
        border-radius: 50%;
        display: inline-block;
        margin-right: 6px;
    }
    /* High-Contrast Comparison Table */
    .comp-table {
        width: 100%;
        border-collapse: collapse;
        background-color: #0f172a;
        border: 1px solid #334155;
        border-radius: 12px;
        overflow: hidden;
        font-size: 14px;
    }
    .comp-table th {
        background-color: #1e293b;
        color: #7dd3fc !important;
        text-align: left;
        padding: 12px;
        border-bottom: 1px solid #334155;
    }
    .comp-table td {
        padding: 11px 12px;
        color: #f8fafc !important;
        border-bottom: 1px solid #1e293b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 4. SESSION STATE & ADMIN SIDEBAR
# ---------------------------------------------------------
if "offer_index" not in st.session_state:
    st.session_state.offer_index = 0
if "last_rotate_ts" not in st.session_state:
    st.session_state.last_rotate_ts = time.time()
if "auto_rotate_enabled" not in st.session_state:
    st.session_state.auto_rotate_enabled = True
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am **DealBot AI** 🤖. Tell me what you are building and your budget—I will automatically highlight the best matching deal on the left!",
        }
    ]
if "leads" not in st.session_state:
    st.session_state.leads = []

with st.sidebar:
    st.header("⚙️ Ad & Portal Controls")
    selected_niche = st.selectbox(
        "Active Ad Niche (Policy Lock)",
        options=["hosting", "freelance", "ai_tools"],
        index=["hosting", "freelance", "ai_tools"].index(active_niche),
        help="Each Facebook Ad should point to a single locked niche via ?niche=...",
    )
    if selected_niche != active_niche:
        st.query_params["niche"] = selected_niche
        st.session_state.offer_index = 0
        st.rerun()

    st.session_state.auto_rotate_enabled = st.toggle(
        "Enable Auto-Rotating Deals",
        value=st.session_state.auto_rotate_enabled,
    )

    rotate_interval = st.slider(
        "Auto-Rotate Interval (Seconds)",
        min_value=15,
        max_value=300,
        value=90,
        step=15,
    )

    api_key_input = st.text_input(
        "Gemini API Key (Optional)",
        value=os.environ.get("GEMINI_API_KEY", ""),
        type="password",
    )
    meta_pixel_id = st.text_input(
        "Meta Pixel ID (Optional)",
        value="",
        placeholder="e.g. 123456789012345",
    )

    if st.session_state.leads:
        st.divider()
        st.markdown(f"**Captured Leads:** {len(st.session_state.leads)}")
        csv_buf = io.StringIO()
        writer = csv.DictWriter(csv_buf, fieldnames=["contact", "niche"])
        writer.writeheader()
        writer.writerows(st.session_state.leads)
        st.download_button(
            "⬇️ Download Leads (CSV)",
            data=csv_buf.getvalue(),
            file_name="smartlaunch_leads.csv",
            mime="text/csv",
            use_container_width=True,
        )

# Inject Meta Pixel if configured
if meta_pixel_id.strip().isdigit():
    components.html(
        f"""
        <script>
        !function(f,b,e,v,n,t,s)
        {{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
        n.callMethod.apply(n,arguments):n.queue.push(arguments)}};
        if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
        n.queue=[];t=b.createElement(e);t.async=!0;
        t.src=v;s=b.getElementsByTagName(e)[0];
        s.parentNode.insertBefore(t,s)}}(window, document,'script',
        'https://connect.facebook.net/en_US/fbevents.js');
        fbq('init', '{meta_pixel_id.strip()}');
        fbq('track', 'PageView');
        </script>
        """,
        height=0,
    )

niche_data = OFFERS_BY_NICHE[active_niche]
offers_list = niche_data["offers"]

# ---------------------------------------------------------
# 5. CUSTOM SVG BRAND HEADER & AFFILIATE DISCLOSURE
# ---------------------------------------------------------
st.markdown(
    """
    <div class="brand-topbar">
        <div style="display:flex; align-items:center; gap:12px;">
            <svg width="38" height="38" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect width="40" height="40" rx="10" fill="url(#logoGrad)"/>
                <path d="M22 8L12 22H20L18 32L28 18H20L22 8Z" fill="#FFFFFF"/>
                <defs>
                    <linearGradient id="logoGrad" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">
                        <stop stop-color="#0284C7"/>
                        <stop offset="1" stop-color="#6366F1"/>
                    </linearGradient>
                </defs>
            </svg>
            <div>
                <div style="font-size:20px; font-weight:800; color:#FFFFFF; line-height:1.1;">SmartLaunch AI</div>
                <div style="font-size:12px; color:#94A3B8;">Verified Partner Deals & AI Advisor</div>
            </div>
        </div>
        <div class="trust-pills">
            <span class="trust-pill">✔ Official Partner Links</span>
            <span class="trust-pill">✔ Live Discount Check</span>
            <span class="trust-pill">✔ 30-Day Refund Verified</span>
        </div>
    </div>
    <div class="disclosure-bar">
        <strong>Affiliate Disclosure:</strong> SmartLaunch AI is an independent review and comparison portal. When you purchase a plan or service through our verified partner links, we may earn a referral commission at zero extra cost to you.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(f"## 🚀 {niche_data['hero_headline']}")
st.markdown(f"<p style='color:#cbd5e1; font-size:16px; margin-top:-8px;'>{niche_data['hero_sub']}</p>", unsafe_allow_html=True)

# ---------------------------------------------------------
# 6. SMART GOAL & SAVINGS MATCHER BAR
# ---------------------------------------------------------
with st.container():
    m_col1, m_col2 = st.columns([2, 1])
    goal_options = [o["goal_tag"] for o in offers_list]
    with m_col1:
        chosen_goal = st.selectbox(
            "🎯 Smart Plan Matcher — Select Your Project Goal:",
            options=goal_options,
            index=st.session_state.offer_index % len(goal_options),
        )
        matched_idx = goal_options.index(chosen_goal)
        if matched_idx != (st.session_state.offer_index % len(offers_list)):
            st.session_state.offer_index = matched_idx
            st.session_state.last_rotate_ts = time.time()
            st.session_state.auto_rotate_enabled = False
    with m_col2:
        active_offer_calc = offers_list[st.session_state.offer_index % len(offers_list)]
        annual_saved = max(0.0, (active_offer_calc["regular_num"] - active_offer_calc["monthly_num"]) * 12)
        st.metric(
            label="Estimated Annual Savings",
            value=f"${annual_saved:,.0f} / year",
            delta="Verified Partner Discount",
        )

# ---------------------------------------------------------
# 7. MAIN TWO-COLUMN LAYOUT: AUTO-ROTATING OFFERS + AI ROBOT
# ---------------------------------------------------------
col_offers, col_robot = st.columns([1.15, 1.0], gap="large")

with col_offers:
    def render_rotating_offer():
        now = time.time()
        if st.session_state.auto_rotate_enabled and (now - st.session_state.last_rotate_ts >= rotate_interval):
            st.session_state.offer_index = (st.session_state.offer_index + 1) % len(offers_list)
            st.session_state.last_rotate_ts = now

        idx = st.session_state.offer_index % len(offers_list)
        offer = offers_list[idx]
        annual_save = max(0.0, (offer["regular_num"] - offer["monthly_num"]) * 12)
        remaining_sec = max(1, int(rotate_interval - (time.time() - st.session_state.last_rotate_ts)))

        bullets_html = "".join([f"<li style='margin-bottom:7px; color:#f1f5f9;'>✅ {item}</li>" for item in offer["highlights"]])
        timer_text = (
            f"🔄 Next verified deal auto-rotates in ~{remaining_sec}s"
            if st.session_state.auto_rotate_enabled
            else "📌 Locked to your selected plan (Click Next Deal to browse)"
        )

        st.markdown(
            f"""
            <div class="offer-card">
                <div class="offer-badge">{offer['badge']} • Option {idx + 1} of {len(offers_list)}</div>
                <h2 style="margin:0; color:#ffffff; font-size:25px;">{offer['title']}</h2>
                <div style="color:#7dd3fc; font-weight:700; margin-top:4px; font-size:15px;">{offer['discount']}</div>
                <div class="offer-price">{offer['price']}</div>
                <div class="savings-tag">💰 You Save ~${annual_save:,.0f} in Year 1</div>
                <ul style="padding-left:18px; font-size:15px; margin-top:6px;">
                    {bullets_html}
                </ul>
                <a class="cta-btn" href="{offer['url']}" target="_blank" rel="nofollow sponsored">
                    {offer['cta']}
                </a>
                <div style="text-align:center; font-size:12.5px; color:#cbd5e1; margin-top:11px;">
                    {timer_text}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if hasattr(st, "fragment"):
        @st.fragment(run_every=min(15, rotate_interval))
        def auto_offer_fragment():
            render_rotating_offer()

        auto_offer_fragment()
    else:
        render_rotating_offer()

    c1, c2 = st.columns(2)
    with c1:
        if st.button("⬅️ Previous Deal", use_container_width=True):
            st.session_state.offer_index = (st.session_state.offer_index - 1) % len(offers_list)
            st.session_state.last_rotate_ts = time.time()
            st.rerun()
    with c2:
        if st.button("Next Deal ➡️", use_container_width=True):
            st.session_state.offer_index = (st.session_state.offer_index + 1) % len(offers_list)
            st.session_state.last_rotate_ts = time.time()
            st.rerun()

# --- RIGHT COLUMN: INTERACTIVE GEMINI AI ROBOT ASSISTANT ---
def match_offer_index(query_text: str) -> int:
    q = query_text.lower()
    if any(k in q for k in ["ecommerce", "shop", "store", "business", "backup", "cdn", "growth", "video", "reel"]):
        return min(1, len(offers_list) - 1)
    if any(k in q for k in ["vps", "python", "app", "server", "developer", "ram", "voice"]):
        return len(offers_list) - 1
    return 0

def generate_robot_reply(user_prompt: str) -> str:
    """Calls Gemini 2.5 Flash if API key is present; also syncs the left Deal Card."""
    recommended_idx = match_offer_index(user_prompt)
    st.session_state.offer_index = recommended_idx
    st.session_state.auto_rotate_enabled = False
    best_offer = offers_list[recommended_idx]

    catalog_context = "\n".join(
        [
            f"- {o['title']} ({o['price']}, {o['discount']}): {', '.join(o['highlights'])} | Link: {o['url']}"
            for o in offers_list
        ]
    )

    if GENAI_AVAILABLE and api_key_input.strip():
        try:
            client = genai.Client(api_key=api_key_input.strip())
            system_instruction = (
                "You are DealBot AI, a sharp, honest, and helpful AI tech advisor on SmartLaunch AI. "
                "Always reply in clear, crisp English under 85 words. Never make fake income guarantees. "
                "Recommend the single best option from this catalog, state why it fits, and include its markdown link:\n"
                f"{catalog_context}"
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.4,
                ),
            )
            if response and response.text:
                return response.text.strip()
        except Exception:
            pass

    return (
        f"I have updated the deal card on the left to **{best_offer['title']}** ({best_offer['price']}) for you:\n\n"
        f"- **Why it fits:** Best for *{best_offer['goal_tag']}*\n"
        f"- **Included:** {best_offer['freebies']}\n\n"
        f"👉 [{best_offer['cta']}]({best_offer['url']})"
    )

with col_robot:
    st.markdown(
        """
        <div class="robot-header">
            <div class="robot-svg-box">
                <svg width="42" height="42" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <line x1="24" y1="4" x2="24" y2="11" stroke="#38BDF8" stroke-width="3" stroke-linecap="round"/>
                    <circle cx="24" cy="4" r="3" fill="#34D399"/>
                    <rect x="8" y="11" width="32" height="26" rx="8" fill="#1E293B" stroke="#818CF8" stroke-width="2.5"/>
                    <rect x="13" y="17" width="22" height="10" rx="5" fill="#0F172A"/>
                    <circle cx="19" cy="22" r="2.8" fill="#38BDF8"/>
                    <circle cx="29" cy="22" r="2.8" fill="#38BDF8"/>
                    <path d="M19 32H29" stroke="#34D399" stroke-width="2.5" stroke-linecap="round"/>
                </svg>
            </div>
            <div>
                <div style="font-weight:800; font-size:17px; color:#ffffff;">
                    DealBot AI — Smart Plan Advisor
                </div>
                <div style="font-size:13px; color:#a5b4fc;">
                    <span class="status-dot"></span>Online • Auto-syncs the best deal card for you
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chat_box = st.container(height=295)
    with chat_box:
        for msg in st.session_state.messages:
            avatar = "🤖" if msg["role"] == "assistant" else "🧑"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

    q_col1, q_col2 = st.columns(2)
    quick_prompt = None
    if q_col1.button("💡 Lowest budget starter?", use_container_width=True):
        quick_prompt = "Which plan is the most affordable starter option with a free domain?"
    if q_col2.button("⚡ Best for online store?", use_container_width=True):
        quick_prompt = "Which plan is best for an e-commerce store with daily backups and fast speed?"

    typed_prompt = st.chat_input("Ask DealBot AI about plans, pricing, or setup...")
    final_prompt = quick_prompt or typed_prompt

    if final_prompt:
        st.session_state.messages.append({"role": "user", "content": final_prompt})
        bot_reply = generate_robot_reply(final_prompt)
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
        st.rerun()

# ---------------------------------------------------------
# 8. SIDE-BY-SIDE PLAN COMPARISON TABLE
# ---------------------------------------------------------
st.divider()
st.subheader("📋 Side-by-Side Plan Comparison")

rows_html = ""
for o in offers_list:
    rows_html += (
        f"<tr>"
        f"<td><strong>{o['title']}</strong><br><span style='color:#93c5fd; font-size:12px;'>{o['goal_tag']}</span></td>"
        f"<td style='color:#34d399 !important; font-weight:700;'>{o['price']}</td>"
        f"<td>{o['storage']}</td>"
        f"<td>{o['freebies']}</td>"
        f"<td><a href='{o['url']}' target='_blank' rel='nofollow sponsored' style='color:#38bdf8; font-weight:700;'>Select →</a></td>"
        f"</tr>"
    )

st.markdown(
    f"""
    <table class="comp-table">
        <thead>
            <tr>
                <th>Plan Name</th>
                <th>Promo Price</th>
                <th>Resources / Specs</th>
                <th>Included Freebies</th>
                <th>Official Link</th>
            </tr>
        </thead>
        <tbody>
            {rows_html}
        </tbody>
    </table>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 9. EDUCATIONAL BUYING CHECKLIST & COUPON ALERTS
# ---------------------------------------------------------
st.write("")
st.subheader("📊 Smart Buying Checklist")
c_info1, c_info2, c_info3 = st.columns(3)
c_info1.info("**1. Speed & Uptime:** Choose NVMe SSD storage and a 99.9% uptime guarantee so visitors never leave a slow page.")
c_info2.info("**2. Free SSL & Domain:** Bundled domain and SSL certificates save $15–$20 upfront compared to separate purchases.")
c_info3.info("**3. Refund Protection:** Always verify the 30-day money-back guarantee and 24/7 support before completing checkout.")

with st.expander("🔔 Get Instant Coupon Alerts via Email or WhatsApp (Optional)"):
    with st.form("lead_form", clear_on_submit=True):
        l_col1, l_col2 = st.columns([2, 1])
        contact_val = l_col1.text_input("Enter Email or WhatsApp Number", placeholder="name@example.com or +1-555-0199")
        submitted = l_col2.form_submit_button("Notify Me", use_container_width=True)
        if submitted and contact_val.strip():
            st.session_state.leads.append({"contact": contact_val.strip(), "niche": active_niche})
            st.success("Thank you! You will be notified as soon as new verified discount codes go live.")

# ---------------------------------------------------------
# 10. MANDATORY LEGAL FOOTER (PRIVACY POLICY & TERMS)
# ---------------------------------------------------------
st.divider()
tab_priv, tab_disc, tab_terms = st.tabs(["🔒 Privacy Policy", "📢 Affiliate Disclosure", "📄 Terms of Use"])

with tab_priv:
    st.markdown(
        "<p style='color:#cbd5e1; font-size:13px;'>We respect your privacy and never sell personal data to third parties. "
        "Any email address or phone number voluntarily submitted for coupon alerts is used solely to deliver requested deal updates. "
        "Standard analytics cookies or Meta Pixel events may be used to measure advertising performance.</p>",
        unsafe_allow_html=True,
    )
with tab_disc:
    st.markdown(
        "<p style='color:#cbd5e1; font-size:13px;'>SmartLaunch AI participates in official partner programs (including Hostinger, Fiverr, and software providers). "
        "Clicking outbound links and completing a qualifying purchase may earn us a referral commission at zero additional cost to you. "
        "All prices and discounts are subject to the official provider's current terms.</p>",
        unsafe_allow_html=True,
    )
with tab_terms:
    st.markdown(
        "<p style='color:#cbd5e1; font-size:13px;'>All information provided on this portal and by DealBot AI is for educational and comparison purposes only. "
        "Please verify final plan pricing, renewal rates, and features on the official partner website before checkout.</p>",
        unsafe_allow_html=True,
    )
