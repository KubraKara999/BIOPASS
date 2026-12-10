import time
import streamlit as st

st.set_page_config(page_title="BioPass", page_icon="🔴", layout="centered")

RED = "#E30613"
DARK = "#A8000D"
FARE = 20.0  # tek geçiş ücreti (TL)

CSS = """
<style>
.block-container {max-width: 430px; padding-top: 1rem;}
#MainMenu, footer, header {visibility: hidden;}
.stButton > button {background: RED; color: white; border-radius: 14px; border: none;
    font-weight: 600; width: 100%; padding: .6rem;}
.stButton > button:hover {background: DARK; color: white;}
.logo {font-size: 28px; font-weight: 800; color: RED; text-align: center; margin-bottom: 4px;}
.logo span {color: #222;}
.card {background: linear-gradient(135deg, RED, DARK); color: white; border-radius: 20px;
    padding: 20px; margin-bottom: 8px; box-shadow: 0 6px 16px rgba(227,6,19,.30);}
.card .name {font-size: 14px; opacity: .85;}
.card .no {font-size: 18px; letter-spacing: 2px; margin: 14px 0;}
.card .bal {font-size: 30px; font-weight: 800;}
.card .fp {font-size: 13px; margin-top: 8px; opacity: .95;}
.slide {border-radius: 24px; padding: 40px 24px; text-align: center; min-height: 320px;
    display: flex; flex-direction: column; justify-content: center;}
.slide .small {font-size: 15px; opacity: .85;}
.slide .big {font-size: 44px; font-weight: 800; margin: 12px 0; line-height: 1.1;}
.slide .sub {font-size: 16px;}
.fpicon {font-size: 90px; text-align: center;}
.center {text-align: center;}
.gate-ok {background: #e8f7ee; color: #146c2e; border-radius: 16px; padding: 24px;
    text-align: center; font-size: 20px; font-weight: 700;}
.gate-no {background: #fdeaea; color: RED; border-radius: 16px; padding: 24px;
    text-align: center; font-size: 20px; font-weight: 700;}
</style>
""".replace("RED", RED).replace("DARK", DARK)
st.markdown(CSS, unsafe_allow_html=True)

# ---------- Durum (session_state) ----------
if "cards" not in st.session_state:
    st.session_state.cards = [
        {"name": "Öğrenci Kartım", "no": "5312 •••• •••• 4821", "balance": 120.0, "fp": False},
        {"name": "Tam Kart", "no": "5312 •••• •••• 9007", "balance": 45.5, "fp": False},
    ]
if "topup_stage" not in st.session_state:
    st.session_state.topup_stage = "amount"   # amount -> scan -> done
if "slide" not in st.session_state:
    st.session_state.slide = 0
if "trips" not in st.session_state:
    st.session_state.trips = []
if "gate_result" not in st.session_state:
    st.session_state.gate_result = None


def get_card(name):
    return next(c for c in st.session_state.cards if c["name"] == name)


st.markdown('<div class="logo">Bio<span>Pass</span></div>', unsafe_allow_html=True)

tab_cards, tab_topup, tab_gate, tab_wrapped = st.tabs(
    ["💳 Kartlar", "➕ Yükle", "🚇 Geçiş", "✨ Özet"]
)

# ---------- 1) Kartlarım + parmak izi tanımlama ----------
with tab_cards:
    for i, c in enumerate(st.session_state.cards):
        fp_text = "🔒 Parmak izi tanımlı" if c["fp"] else "⚠️ Parmak izi tanımsız"
        st.markdown(
            f"""<div class="card">
                <div class="name">{c['name']}</div>
                <div class="no">{c['no']}</div>
                <div class="bal">₺{c['balance']:.2f}</div>
                <div class="fp">{fp_text}</div>
            </div>""",
            unsafe_allow_html=True,
        )
        if not c["fp"]:
            if st.button("👆 Parmak izi tanımla", key=f"enroll_{i}"):
                with st.spinner("Parmak izi taranıyor... (3 kez okutun)"):
                    time.sleep(2.5)
                c["fp"] = True
                st.rerun()
        else:
            if st.button("Parmak izini kaldır", key=f"remove_{i}"):
                c["fp"] = False
                st.rerun()
        st.write("")

# ---------- 2) Bakiye Yükle ----------
with tab_topup:
    stage = st.session_state.topup_stage

    if stage == "amount":
        names = [c["name"] for c in st.session_state.cards]
        st.session_state.sel_card = st.selectbox("Kart seç", names)
        st.session_state.sel_amount = st.radio(
            "Tutar (₺)", [50, 100, 200, 500], horizontal=True
        )
        if st.button("Devam et"):
            st.session_state.topup_stage = "scan"
            st.rerun()

    elif stage == "scan":
        card = get_card(st.session_state.sel_card)
        st.markdown(
            f"<div class='center'><h4>₺{st.session_state.sel_amount} yüklenecek</h4>"
            "<p>Parmak izini okutarak onayla</p></div>",
            unsafe_allow_html=True,
        )
        st.markdown("<div class='fpicon'>👆</div>", unsafe_allow_html=True)
        if not card["fp"]:
            st.warning("Bu kartta parmak izi tanımlı değil. Önce Kartlar sekmesinden tanımla.")
        elif st.button("Parmak izini okut"):
            with st.spinner("Parmak izi doğrulanıyor..."):
                time.sleep(2)
            card["balance"] += st.session_state.sel_amount
            st.session_state.topup_stage = "done"
            st.rerun()
        if st.button("Vazgeç"):
            st.session_state.topup_stage = "amount"
            st.rerun()

    else:  # done
        st.success(f"✅ Doğrulandı! ₺{st.session_state.sel_amount} bakiye yüklendi.")
        st.balloons()
        if st.button("Yeni yükleme"):
            st.session_state.topup_stage = "amount"
            st.rerun()

# ---------- 3) Turnike / Geçiş ----------
with tab_gate:
    st.markdown(f"**Turnike simülasyonu** · geçiş ücreti ₺{FARE:.2f}")
    names = [c["name"] for c in st.session_state.cards]
    gate_card = st.selectbox("Kart", names, key="gate_card")
    station = st.selectbox(
        "İstasyon", ["Kadıköy", "Ayrılık Çeşmesi", "Üsküdar", "Taksim", "Levent", "Yenikapı"]
    )
    stranger = st.checkbox("Başka biri okutuyor (test)")

    st.markdown("<div class='fpicon'>👆</div>", unsafe_allow_html=True)
    if st.button("Parmak izini okut", key="gate_scan"):
        with st.spinner("Parmak izi eşleştiriliyor..."):
            time.sleep(1.2)
        card = get_card(gate_card)
        if not card["fp"]:
            st.session_state.gate_result = ("no", "Bu kartta parmak izi tanımlı değil")
        elif stranger:
            st.session_state.gate_result = ("no", "Parmak izi eşleşmedi ❌")
        elif card["balance"] < FARE:
            st.session_state.gate_result = ("no", "Yetersiz bakiye")
        else:
            card["balance"] -= FARE
            st.session_state.trips.insert(
                0, {"İstasyon": station, "Kart": card["name"], "Ücret": f"₺{FARE:.2f}",
                    "Saat": time.strftime("%H:%M:%S")}
            )
            st.session_state.gate_result = (
                "ok", f"Geçiş başarılı ✅<br><small>Kalan bakiye: ₺{card['balance']:.2f}</small>"
            )

    res = st.session_state.gate_result
    if res:
        st.markdown(f"<div class='gate-{res[0]}'>{res[1]}</div>", unsafe_allow_html=True)

    if st.session_state.trips:
        st.markdown("**Son geçişler**")
        st.table(st.session_state.trips[:5])

# ---------- 4) Yolculuk Özeti (Wrapped) ----------
SLIDES = [
    {"bg": RED, "fg": "white", "small": "BioPass 2026", "big": "Yolculuk Özetin Hazır",
     "sub": "Hadi İstanbul'daki yılına bakalım 👀"},
    {"bg": "white", "fg": RED, "small": "En çok gittiğin ilçe", "big": "Kadıköy",
     "sub": "Bu yıl 47 kez uğradın"},
    {"bg": DARK, "fg": "white", "small": "En sevdiğin hat", "big": "M4",
     "sub": "Kadıköy – Tavşantepe, 112 yolculuk"},
    {"bg": "white", "fg": RED, "small": "Toplam", "big": "312 yolculuk",
     "sub": "Yaklaşık 1.240 km yol yaptın"},
    {"bg": RED, "fg": "white", "small": "En yoğun saatin", "big": "08:15",
     "sub": "Tam bir sabah insanısın ☀️"},
    {"bg": DARK, "fg": "white", "small": "Bu yılın unvanı", "big": "Metro Gezgini 🚇",
     "sub": "Seneye görüşürüz!"},
]

with tab_wrapped:
    s = SLIDES[st.session_state.slide]
    border = f"border: 2px solid {RED};" if s["bg"] == "white" else ""
    st.markdown(
        f"""<div class="slide" style="background:{s['bg']}; color:{s['fg']}; {border}">
            <div class="small">{s['small']}</div>
            <div class="big">{s['big']}</div>
            <div class="sub">{s['sub']}</div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.progress((st.session_state.slide + 1) / len(SLIDES))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("◀ Geri") and st.session_state.slide > 0:
            st.session_state.slide -= 1
            st.rerun()
    with col2:
        if st.button("İleri ▶") and st.session_state.slide < len(SLIDES) - 1:
            st.session_state.slide += 1
            st.rerun()
