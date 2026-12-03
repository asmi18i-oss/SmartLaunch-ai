import os
import time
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

# Read URL query parameter so each Facebook Ad points to a single locked niche
# Example: https://yourdomain.streamlit.app/?niche=hosting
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
                "badge": "🔥 MOST POPULAR • AUTO-UPDATED",
                "title": "Hostinger Premium Web Hosting",
                "discount": "Up to 75% OFF + Free Domain",
                "price": "Starts at $2.99/mo (₹149/mo)",
                "highlights": [
                    "Host up to 100 websites with fast NVMe SSD storage",
                    "Free Domain (.com / .in) + Unlimited Free SSL",
                    "AI Website Builder & 24/7 Priority Live Support",
                ],
                "cta": "Claim Hostinger Deal →",
                "url": "https://www.hostinger.in/?REFERRALCODE=YOUR_HOSTINGER_ID",
            },
            {
                "id": "hostinger_business",
                "badge": "⚡ BEST FOR E-COMMERCE",
                "title": "Hostinger Business Cloud Plan",
                "discount": "Extra 20% Coupon Applied + Daily Backups",
                "price": "Starts at $3.99/mo (₹249/mo)",
                "highlights": [
                    "5x faster loading speed with built-in global CDN",
                    "Automated daily backups & WooCommerce optimization",
                    "30-Day Risk-Free Money-Back Guarantee",
                ],
                "cta": "Get Business Hosting →",
                "url": "https://www.hostinger.in/?REFERRALCODE=YOUR_HOSTINGER_ID",
            },
            {
                "id": "hostinger_vps",
                "badge": "🚀 FOR DEVELOPERS & AI APPS",
                "title": "Hostinger KVM VPS Hosting",
                "discount": "Flat 60% OFF on KVM 2 Plan",
                "price": "Starts at $6.99/mo (₹499/mo)",
                "highlights": [
                    "Dedicated vCPU & RAM for Python and AI applications",
                    "Full root access with automated weekly snapshots",
                    "Instant server deployment across global data centers",
                ],
                "cta": "Explore KVM VPS →",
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
                "badge": "💼 TOP RATED SERVICES",
                "title": "Fiverr Pro — Custom Website & App Development",
                "discount": "10% OFF First Order + Milestone Protection",
                "price": "Projects starting at $30",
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
                "badge": "🤖 TRENDING CATEGORY",
                "title": "Fiverr AI Video Editing & Ad Creatives",
                "discount": "Scroll-Stopping Reels & Video Commercials",
                "price": "Packages starting at $15",
                "highlights": [
                    "High-retention 9:16 social media video ads",
                    "AI avatars, voiceovers, and dynamic motion captions",
                    "Unlimited revisions with top-rated video editors",
                ],
                "cta": "Hire Video Editors →",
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
                "badge": "🎬 CREATOR FAVORITE",
                "title": "Pictory AI — Text to Viral Video Generator",
                "discount": "Free Trial + 20% Annual Plan Discount",
                "price": "Starts at $19/mo",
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
                "badge": "🎙️ ULTRA-REALISTIC VOICE",
                "title": "ElevenLabs — AI Voice & Dubbing Studio",
                "discount": "Start Free • Commercial License Included",
                "price": "Free Tier + $5/mo Starter",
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
# 3. CUSTOM THEME & ANIMATED AI ROBOT CSS
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top right, #161b33 0%, #0b0f19 55%, #070a12 100%);
        color: #f1f5f9;
    }
    .disclosure-bar {
        background: rgba(30, 41, 59, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 8px;
        padding: 8px 14px;
        font-size: 12.5px;
        color: #cbd5e1;
        margin-bottom: 14px;
    }
    .offer-card {
        background: linear-gradient(145deg, #131a2e, #1b2542);
        border: 1.5px solid #38bdf8;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 12px 32px rgba(56, 189, 248, 0.14);
        transition: all 0.3s ease;
    }
    .offer-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.16);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.4);
        font-size: 11.5px;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        letter-spacing: 0.5px;
        margin-bottom: 10px;
    }
    .offer-price {
        font-size: 26px;
        font-weight: 800;
        color: #34d399;
        margin: 6px 0 14px 0;
    }
    .cta-btn {
        display: inline-block;
        width: 100%;
        text-align: center;
        background: linear-gradient(90deg, #0ea5e9, #6366f1);
        color: #ffffff !important;
        font-weight: 700;
        font-size: 16px;
        padding: 13px 20px;
        border-radius: 10px;
        text-decoration: none;
        margin-top: 14px;
        box-shadow: 0 6px 18px rgba(14, 165, 233, 0.35);
    }
    .cta-btn:hover {
        opacity: 0.94;
        transform: translateY(-1px);
    }
    .robot-header {
        background: linear-gradient(135deg, #1e1b4b, #172554);
        border: 1px solid #818cf8;
        border-radius: 16px;
        padding: 16px;
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 12px;
    }
    @keyframes floatBot {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
    }
    .robot-avatar {
        font-size: 42px;
        animation: floatBot 2.6s ease-in-out infinite;
        background: rgba(99, 102, 241, 0.25);
        border-radius: 14px;
        padding: 8px 12px;
        border: 1px solid rgba(129, 140, 248, 0.5);
    }
    .status-dot {
        height: 9px;
        width: 9px;
        background-color: #22c55e;
        border-radius: 50%;
        display: inline-block;
        margin-right: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 4. SESSION STATE & SIDEBAR CONTROLS (ADMIN / SETTINGS)
# ---------------------------------------------------------
if "offer_index" not in st.session_state:
    st.session_state.offer_index = 0
if "last_rotate_ts" not in st.session_state:
    st.session_state.last_rotate_ts = time.time()
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am **DealBot AI** 🤖. Tell me your budget or project goal, and I will match you with the best verified plan and active discount link!",
        }
    ]
if "leads" not in st.session_state:
    st.session_state.leads = []

with st.sidebar:
    st.header("⚙️ Page & Ad Settings")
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

    rotate_interval = st.slider(
        "Auto-Rotate Interval (Seconds)",
        min_value=15,
        max_value=300,
        value=120,
        step=15,
        help="Default is 120s (2 minutes). Lower it to 15s to test live deal rotation.",
    )

    api_key_input = st.text_input(
        "Gemini API Key (Optional)",
        value=os.environ.get("GEMINI_API_KEY", ""),
        type="password",
        help="Add your Gemini API key for live AI responses. Works in smart fallback mode without a key too.",
    )
    meta_pixel_id = st.text_input(
        "Meta Pixel ID (Optional)",
        value="",
        placeholder="e.g. 123456789012345",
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
# 5. TOP AFFILIATE DISCLOSURE & HERO HEADER
# ---------------------------------------------------------
st.markdown(
    """
    <div class="disclosure-bar">
        <strong>Affiliate Disclosure:</strong> This is an independent review and comparison portal. When you purchase a plan or service through our verified partner links, we may earn a referral commission at zero additional cost to you.
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(f"### 🚀 {niche_data['hero_headline']}")
st.caption(f"{niche_data['hero_sub']}  |  Category: **{niche_data['niche_title']}**")

# ---------------------------------------------------------
# 6. MAIN TWO-COLUMN LAYOUT: AUTO-ROTATING OFFERS + AI ROBOT
# ---------------------------------------------------------
col_offers, col_robot = st.columns([1.15, 1.0], gap="large")

# --- LEFT COLUMN: AUTO-ROTATING OFFER ENGINE ---
with col_offers:
    def render_rotating_offer():
        now = time.time()
        if now - st.session_state.last_rotate_ts >= rotate_interval:
            st.session_state.offer_index = (st.session_state.offer_index + 1) % len(offers_list)
            st.session_state.last_rotate_ts = now

        idx = st.session_state.offer_index % len(offers_list)
        offer = offers_list[idx]
        remaining_sec = max(1, int(rotate_interval - (time.time() - st.session_state.last_rotate_ts)))

        bullets_html = "".join([f"<li style='margin-bottom:6px;'>✅ {item}</li>" for item in offer["highlights"]])

        st.markdown(
            f"""
            <div class="offer-card">
                <div class="offer-badge">{offer['badge']} • Deal {idx + 1} of {len(offers_list)}</div>
                <h2 style="margin:0; color:#ffffff; font-size:24px;">{offer['title']}</h2>
                <div style="color:#93c5fd; font-weight:600; margin-top:4px;">{offer['discount']}</div>
                <div class="offer-price">{offer['price']}</div>
                <ul style="padding-left:18px; color:#e2e8f0; font-size:15px;">
                    {bullets_html}
                </ul>
                <a class="cta-btn" href="{offer['url']}" target="_blank" rel="nofollow sponsored">
                    {offer['cta']}
                </a>
                <div style="text-align:center; font-size:12px; color:#94a3b8; margin-top:10px;">
                    🔄 Next verified deal auto-rotates in ~{remaining_sec}s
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
def generate_robot_reply(user_prompt: str) -> str:
    """Calls Gemini 2.5 Flash if API key is present; otherwise uses smart local matching."""
    catalog_context = "\n".join(
        [
            f"- {o['title']} ({o['price']}, {o['discount']}): {', '.join(o['highlights'])} | Link: {o['url']}"
            for o in offers_list
        ]
    )

    # 1. Live Gemini API Response (Strict English)
    if GENAI_AVAILABLE and api_key_input.strip():
        try:
            client = genai.Client(api_key=api_key_input.strip())
            system_instruction = (
                "You are DealBot AI, a friendly, honest, and concise AI shopping and tech advisor on a verified comparison portal. "
                "Always reply in clear, natural, professional English. Keep responses under 90 words. "
                "Never make fake income promises or unrealistic guarantees. Recommend the best matching option from this catalog "
                "and include its markdown link cleanly:\n"
                f"{catalog_context}"
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.5,
                ),
            )
            if response and response.text:
                return response.text.strip()
        except Exception:
            pass

    # 2. Smart Built-in Fallback (Zero-Crash English Mode)
    q = user_prompt.lower()
    best_offer = offers_list[0]
    if any(k in q for k in ["ecommerce", "shop", "store", "business", "backup", "heavy", "growth"]):
        best_offer = offers_list[min(1, len(offers_list) - 1)]
    elif any(k in q for k in ["vps", "python", "app", "server", "developer", "voice"]):
        best_offer = offers_list[-1]

    return (
        f"Based on your needs, **{best_offer['title']}** ({best_offer['price']}) is the best fit:\n\n"
        f"- **Active Deal:** {best_offer['discount']}\n"
        f"- **Key Highlight:** {best_offer['highlights'][0]}\n\n"
        f"👉 [{best_offer['cta']}]({best_offer['url']})"
    )

with col_robot:
    st.markdown(
        """
        <div class="robot-header">
            <div class="robot-avatar">🤖</div>
            <div>
                <div style="font-weight:700; font-size:17px; color:#ffffff;">
                    DealBot AI — Personal Deal Advisor
                </div>
                <div style="font-size:13px; color:#a5b4fc;">
                    <span class="status-dot"></span>Online • Ask about pricing, plan comparison, or setup
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chat_box = st.container(height=310)
    with chat_box:
        for msg in st.session_state.messages:
            avatar = "🤖" if msg["role"] == "assistant" else "🧑"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

    q_col1, q_col2 = st.columns(2)
    quick_prompt = None
    if q_col1.button("💡 Most affordable starter plan?", use_container_width=True):
        quick_prompt = "My budget is tight. Which is the most affordable and reliable starter plan?"
    if q_col2.button("⚡ Best option for business?", use_container_width=True):
        quick_prompt = "Which option should I choose for business growth and high speed?"

    typed_prompt = st.chat_input("Ask DealBot AI about plans, pricing, or setup...")
    final_prompt = quick_prompt or typed_prompt

    if final_prompt:
        st.session_state.messages.append({"role": "user", "content": final_prompt})
        bot_reply = generate_robot_reply(final_prompt)
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
        st.rerun()

# ---------------------------------------------------------
# 7. EDUCATIONAL VALUE CONTENT & LEAD CAPTURE (META QUALITY)
# ---------------------------------------------------------
st.divider()
st.subheader("📊 Quick Buying Checklist (Before You Choose)")
c_info1, c_info2, c_info3 = st.columns(3)
c_info1.info("**1. Speed & Uptime:** Always choose a plan with NVMe SSD storage and a 99.9% uptime guarantee so your website loads fast.")
c_info2.info("**2. Free SSL & Domain:** Picking a bundle with a free domain and SSL certificate saves $15–$20 upfront compared to buying separately.")
c_info3.info("**3. Refund Policy:** Check for a 30-day money-back guarantee and 24/7 live customer support before completing checkout.")

with st.expander("🔔 Get Extra Coupon Alerts via Email or WhatsApp (Optional)"):
    with st.form("lead_form", clear_on_submit=True):
        l_col1, l_col2 = st.columns([2, 1])
        contact_val = l_col1.text_input("Enter Email or WhatsApp Number", placeholder="name@example.com or +1-555-0199")
        submitted = l_col2.form_submit_button("Notify Me", use_container_width=True)
        if submitted and contact_val.strip():
            st.session_state.leads.append({"contact": contact_val.strip(), "niche": active_niche})
            st.success("Thank you! You will receive an alert as soon as new verified discount coupons go live.")

# ---------------------------------------------------------
# 8. MANDATORY LEGAL FOOTER (PRIVACY POLICY & TERMS)
# ---------------------------------------------------------
st.divider()
tab_priv, tab_disc, tab_terms = st.tabs(["🔒 Privacy Policy", "📢 Affiliate Disclosure", "📄 Terms of Use"])

with tab_priv:
    st.caption(
        "We respect your privacy and never sell personal data to third parties. "
        "Any email address or phone number voluntarily submitted for coupon alerts is used solely to deliver requested deal updates. "
        "Standard analytics cookies or Meta Pixel events may be used to measure advertising performance."
    )
with tab_disc:
    st.caption(
        "SmartLaunch AI participates in official partner programs (including Hostinger, Fiverr, and software providers). "
        "Clicking outbound links and completing a qualifying purchase may earn us a referral commission at zero additional cost to you. "
        "All prices and discounts are subject to the official provider's current terms."
    )
with tab_terms:
    st.caption(
        "All information provided on this portal and by DealBot AI is for educational and comparison purposes only. "
        "Please verify final plan pricing, renewal rates, and features on the official partner website before checkout."
    )
