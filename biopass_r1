import random
import time
import streamlit as st

st.set_page_config(page_title="BioPass", page_icon="🔴", layout="centered")

RED = "#E30613"
DARK = "#A8000D"
FARE = 20.0          # tek geçiş ücreti (TL)
PASSWORD = "1234"    # demo şifresi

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
.qrbox {display: flex; justify-content: center; margin: 10px 0;}
.qrbox svg {border: 3px solid RED; border-radius: 16px; padding: 4px; background: white;}
.hero {text-align: center; padding: 30px 0 10px 0;}
.hero .lock {font-size: 64px;}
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
defaults = {
    "mode": "login",          # login | qr | app
    "topup_stage": "amount",  # amount -> scan -> done
    "slide": 0,
    "trips": [],
    "gate_result": None,
    "qr_seed": 1,
    "qr_result": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def get_card(name):
    return next(c for c in st.session_state.cards if c["name"] == name)


def fake_qr_svg(seed, n=25, px=8):
    """Gerçek QR değil, sunum için QR görünümlü şekil üretir."""
    rnd = random.Random(seed)
    grid = [[rnd.random() < 0.5 for _ in range(n)] for _ in range(n)]

    def finder(r0, c0):
        for r in range(-1, 8):
            for c in range(-1, 8):
                rr, cc = r0 + r, c0 + c
                if 0 <= rr < n and 0 <= cc < n:
                    on = (0 <= r <= 6 and 0 <= c <= 6 and
                          (r in (0, 6) or c in (0, 6) or (2 <= r <= 4 and 2 <= c <= 4)))
                    grid[rr][cc] = on

    finder(0, 0)
    finder(0, n - 7)
    finder(n - 7, 0)
    size = n * px
    rects = "".join(
        f'<rect x="{c * px}" y="{r * px}" width="{px}" height="{px}"/>'
        for r in range(n) for c in range(n) if grid[r][c]
    )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" '
            f'viewBox="-8 -8 {size + 16} {size + 16}"><g fill="#111">{rects}</g></svg>')


def qr_payment(card, key):
    """QR ile ödeme (şifresiz kullanılabilir). Kartın parmak izi gerekmez."""
    st.markdown(
        f"<div class='center'><b>{card['name']}</b><br>"
        f"Bakiye: ₺{card['balance']:.2f}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='qrbox'>{fake_qr_svg(st.session_state.qr_seed)}</div>",
        unsafe_allow_html=True,
    )
    st.caption(f"Ödenecek tutar: ₺{FARE:.2f} · Kodu turnikeye / POS'a okut")

    if st.button("✅ Okutuldu (simülasyon)", key=f"qrpay_{key}"):
        if card["balance"] < FARE:
            st.session_state.qr_result = ("no", "Yetersiz bakiye")
        else:
            card["balance"] -= FARE
            st.session_state.trips.insert(
                0, {"İstasyon": "QR ile ödeme", "Kart": card["name"],
                    "Ücret": f"₺{FARE:.2f}", "Saat": time.strftime("%H:%M:%S")}
            )
            st.session_state.qr_seed += 1
            st.session_state.qr_result = (
                "ok", f"Ödeme başarılı ✅<br><small>Kalan bakiye: ₺{card['balance']:.2f}</small>"
            )
        st.rerun()
    if st.button("🔄 Kodu yenile", key=f"qrnew_{key}"):
        st.session_state.qr_seed += 1
        st.session_state.qr_result = None
        st.rerun()

    res = st.session_state.qr_result
    if res:
        st.markdown(f"<div class='gate-{res[0]}'>{res[1]}</div>", unsafe_allow_html=True)


st.markdown('<div class="logo">Bio<span>Pass</span></div>', unsafe_allow_html=True)

# =====================================================
# GİRİŞ EKRANI (şifre) + şifresiz QR ödeme
# =====================================================
if st.session_state.mode == "login":
    st.markdown(
        "<div class='hero'><div class='lock'>🔐</div><h3>Hoş geldin</h3>"
        "<p>Devam etmek için şifreni gir</p></div>",
        unsafe_allow_html=True,
    )
    pw = st.text_input("Şifre", type="password", label_visibility="collapsed",
                       placeholder="Şifre")
    st.caption("Demo şifre: 1234")
    if st.button("Giriş yap"):
        if pw == PASSWORD:
            st.session_state.mode = "app"
            st.rerun()
        else:
            st.error("Şifre yanlış")
    st.markdown("<div class='center'>veya</div>", unsafe_allow_html=True)
    if st.button("📱 Şifresiz QR ile öde"):
        st.session_state.mode = "qr"
        st.session_state.qr_result = None
        st.rerun()
    st.stop()

if st.session_state.mode == "qr":
    st.markdown(
        "<div class='center'><b>Hızlı QR ödeme</b><br>"
        "<small>Şifresiz modda sadece QR ile ödeme yapılabilir</small></div>",
        unsafe_allow_html=True,
    )
    qr_payment(st.session_state.cards[0], "quick")
    st.write("")
    if st.button("← Şifre ekranına dön"):
        st.session_state.mode = "login"
        st.rerun()
    st.stop()

# =====================================================
# UYGULAMA (şifre girildikten sonra)
# =====================================================
if st.button("🔒 Çıkış yap"):
    st.session_state.mode = "login"
    st.session_state.gate_result = None
    st.session_state.qr_result = None
    st.rerun()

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

    st.divider()
    st.markdown("**veya QR ile öde**")
    qr_payment(get_card(gate_card), "app")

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