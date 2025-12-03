import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import shapiro, spearmanr, pearsonr

# ---------------------------
# page config
# ---------------------------
st.set_page_config(page_title="statistics 1 – survey analysis", layout="wide")

# ---------------------------
# ui style (pink theme + fix cut language buttons)
# ---------------------------
st.markdown(
    """
<style>
/* main background */R
.stApp {
  background:
    radial-gradient(1200px 700px at 25% 10%, rgba(236, 72, 153, 0.18), transparent 60%),
    radial-gradient(1000px 700px at 75% 25%, rgba(244, 114, 182, 0.16), transparent 55%),
    radial-gradient(900px 700px at 55% 90%, rgba(253, 164, 175, 0.18), transparent 55%),
    linear-gradient(180deg, rgba(255,255,255,0.92), rgba(255,255,255,0.92));
}

/* center container look */
.block-container { padding-top: 1.2rem; padding-bottom: 2.5rem; max-width: 1200px; }

/* title */
h1, h2, h3 { letter-spacing: -0.02em; }

/* cards */
.card {
  background: rgba(255,255,255,0.82);
  border: 1px solid rgba(17, 24, 39, 0.06);
  box-shadow: 0 10px 30px rgba(17,24,39,0.06);
  border-radius: 22px;
  padding: 18px 18px 14px 18px;
  backdrop-filter: blur(8px);
}
.card-title {
  font-weight: 900;
  font-size: 1.2rem;
  margin: 0 0 6px 0;
}
.muted { color: rgba(17, 24, 39, 0.65); }

/* colored info boxes */
.box {
  border-radius: 18px;
  padding: 16px 16px;
  border: 1px solid rgba(17, 24, 39, 0.06);
  box-shadow: 0 10px 24px rgba(17,24,39,0.06);
}
.box-blue   { background: rgba(186, 230, 253, 0.55); }
.box-green  { background: rgba(187, 247, 208, 0.55); }
.box-yellow { background: rgba(254, 240, 138, 0.60); }
.box-red    { background: rgba(254, 202, 202, 0.55); }
.box-pink   { background: rgba(251, 207, 232, 0.70); }

.big { font-size: 1.15rem; font-weight: 900; }
.kv  { font-size: 1.05rem; font-weight: 700; margin: 0.2rem 0; }

/* language buttons: make them full width & not cut */
.lang-wrap [data-testid="stColumn"] { padding-top: 0px; }
div.lang-wrap div.stButton > button{
  width: 100%;
  border-radius: 999px;
  padding: 0.9rem 1rem;
  border: 0;
  background: linear-gradient(90deg, rgba(236,72,153,0.92), rgba(217,70,239,0.90));
  color: white;
  font-weight: 900;
  box-shadow: 0 10px 26px rgba(236,72,153,0.22);
}
div.lang-wrap div.stButton > button:hover {
  transform: translateY(-1px);
  box-shadow: 0 14px 30px rgba(236,72,153,0.26);
}

/* primary action buttons */
div.stButton > button {
  width: 100%;
  border-radius: 14px;
  padding: 0.8rem 1rem;
  border: 0;
  background: linear-gradient(90deg, rgba(236,72,153,0.92), rgba(168,85,247,0.92));
  color: white;
  font-weight: 900;
  box-shadow: 0 10px 26px rgba(236,72,153,0.20);
}
div.stButton > button:hover {
  transform: translateY(-1px);
  box-shadow: 0 14px 30px rgba(236,72,153,0.24);
}

/* multiselect chips vibe */
div[data-baseweb="tag"] {
  background-color: rgba(236, 72, 153, 0.92) !important;
  color: white !important;
  border-radius: 999px !important;
  font-weight: 800 !important;
}
div[data-baseweb="tag"] span { color: white !important; }

/* lighten dataframe */
[data-testid="stDataFrame"] {
  background: rgba(255,255,255,0.72);
  border-radius: 16px;
  padding: 6px;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------
# language
# ---------------------------
if "lang" not in st.session_state:
    st.session_state.lang = "id"

T = {
    "id": {
        "lang_id": "🇮🇩 indonesia",
        "lang_en": "🇬🇧 english",
        "title": "Analisis Data Survei",
        "subtitle": "unggah file excel/csv untuk memulai analisis",
        "upload": "unggah dataset (.xlsx atau .csv)",
        "upload_help": "tips: pastikan kolom likert kamu berisi angka (1–5).",
        "preview": "📁 Pratinjau Data",
        "n": "Jumlah Responden",
        "choose_cols": "pilih kolom untuk analisis",
        "desc": "📈 analisis deskriptif",
        "dist": "📊 grafik visual",
        "bar_other": "📊 grafik batang (lainnya)",
        "hist_other": "📈 histogram (lainnya)",
        "assoc": "🧭 analisis asosiasi otomatis",
        "var1": "pilih variabel 1",
        "var2": "pilih variabel 2",
        "dtype": "tipe data",
        "both_numeric": "✅ kedua variabel numeric 😊",
        "not_numeric": "⚠️ salah satu variabel bukan numeric. ubah datanya jadi angka dulu ya.",
        "run": "🚀 jalankan analisis otomatis",
        "normality": "uji normalitas",
        "not_normal_note": "data tidak normal → menggunakan spearman correlation",
        "normal_note": "data cenderung normal → pearson correlation bisa dipakai (spearman tetap ditampilkan untuk pembanding)",
        "corr_result": "hasil korelasi",
        "conclusion": "kesimpulan",
        "scatter": "grafik sebaran",
        "please_upload": "silakan upload file dulu.",
        "no_cols": "belum ada kolom yang dipilih.",
    },
    "en": {
        "lang_id": "🇮🇩 indonesia",
        "lang_en": "🇬🇧 english",
        "title": "survey data analysis",
        "subtitle": "upload an excel/csv to start the analysis",
        "upload": "upload dataset (.xlsx or .csv)",
        "upload_help": "tip: make sure your likert columns are numeric (1–5).",
        "preview": "📁 data preview",
        "n": "number of respondents",
        "choose_cols": "choose columns for analysis",
        "desc": "📈 descriptive analysis",
        "dist": "📊 visual charts",
        "bar_other": "📊 bar charts (others)",
        "hist_other": "📈 histograms (others)",
        "assoc": "🧭 automatic association analysis",
        "var1": "select variable 1",
        "var2": "select variable 2",
        "dtype": "data type",
        "both_numeric": "✅ both variables are numeric 😊",
        "not_numeric": "⚠️ one variable is not numeric. please convert it to numbers first.",
        "run": "🚀 run automatic analysis",
        "normality": "normality test",
        "not_normal_note": "data is not normal → use spearman correlation",
        "normal_note": "data looks normal → pearson can be used (spearman is also shown for comparison)",
        "corr_result": "correlation result",
        "conclusion": "conclusion",
        "scatter": "scatter plot",
        "please_upload": "please upload a file first.",
        "no_cols": "no columns selected.",
    },
}


def t(key: str) -> str:
    return T[st.session_state.lang][key]


def set_lang(lang_code: str):
    st.session_state.lang = lang_code


# ---------------------------
# top language buttons (upload still visible immediately)
# ---------------------------
st.markdown('<div class="lang-wrap">', unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    if st.button(t("lang_id")):
        set_lang("id")
with c2:
    if st.button(t("lang_en")):
        set_lang("en")
st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# hero card
# ---------------------------
st.markdown(
    f"""
<div class="card" style="text-align:center; padding: 26px 18px;">
  <div style="font-size: 3.1rem; font-weight: 950; color: rgba(236,72,153,0.95); line-height: 1.05;">
    {t("title")}
  </div>
  <div class="muted" style="font-size: 1.05rem; margin-top: 8px;">
    {t("subtitle")}
  </div>
  <div class="muted" style="font-size: 0.85rem; margin-top: 14px;">
    made with streamlit
  </div>
</div>
""",
    unsafe_allow_html=True,
)

st.write("")

# ---------------------------
# author info (id/en)
# ---------------------------
author_block_id = """
<div class="box box-pink">
  <div class="big">Profil Penyusun</div>
  <div style="margin-top:10px;">
    <div class="kv">Nama: <b>Keysa Amara</b></div>
    <div class="kv">Prodi: <b>Industrial Engineering</b> (class 1)</div>
    <div class="kv">Kampus: <b>President University</b></div>
    <div class="kv">Dosen: <b>Dr. Edwin Setiawan Nugraha</b></div>
    <div class="kv">Instagram: <b>@kyysaamr</b></div>
  </div>
</div>
"""
author_block_en = """
<div class="box box-pink">
  <div class="big">Author Info</div>
  <div style="margin-top:10px;">
    <div class="kv">Name: <b>Keysa Amara</b></div>
    <div class="kv">Major: <b>Industrial Engineering</b> (class 1)</div>
    <div class="kv">University: <b>President University</b></div>
    <div class="kv">Lecturer: <b>Dr. Edwin Setiawan Nugraha</b></div>
    <div class="kv">Instagram: <b>@kyysaamr</b></div>
  </div>
</div>
"""
st.markdown(author_block_id if st.session_state.lang == "id" else author_block_en, unsafe_allow_html=True)

st.write("")

# ---------------------------
# upload
# ---------------------------
uploaded_file = st.file_uploader(t("upload"), type=["xlsx", "csv"], help=t("upload_help"))
if uploaded_file is None:
    st.info(t("please_upload"))
    st.stop()

# ---------------------------
# 0. read data
# ---------------------------
if uploaded_file.name.endswith(".xlsx"):
    df = pd.read_excel(uploaded_file)
else:
    df = pd.read_csv(uploaded_file)

# find age column automatically (no settings)
possible_age = ["Usia (Age)", "Usia", "Age", "umur", "UMUR"]
age_col = next((c for c in possible_age if c in df.columns), None)


def detect_prefix_cols(frame: pd.DataFrame, prefix: str):
    cols = []
    for c in frame.columns:
        s = str(c).strip()
        if s.lower().startswith(prefix.lower()):
            cols.append(c)

    def key_sort(x):
        s = str(x).strip()
        num = "".join([ch for ch in s if ch.isdigit()])
        return (s[0].lower(), int(num) if num else 9999, s.lower())

    cols = sorted(cols, key=key_sort)
    return cols


X_cols = detect_prefix_cols(df, "X")
Y_cols = detect_prefix_cols(df, "Y")

# fallback: last 12 columns if X/Y not found
if len(X_cols) < 2 or len(Y_cols) < 2:
    likert_cols = list(df.columns[-12:])
    X_cols = likert_cols[:6]
    Y_cols = likert_cols[6:]


# numeric for X & Y
df[X_cols] = df[X_cols].apply(pd.to_numeric, errors="coerce")
df[Y_cols] = df[Y_cols].apply(pd.to_numeric, errors="coerce")

# totals
df["X_total"] = df[X_cols].sum(axis=1, min_count=1)
df["Y_total"] = df[Y_cols].sum(axis=1, min_count=1)

# ---------------------------
# 1. preview
# ---------------------------
st.markdown(f'<div class="card"><div class="card-title">{t("preview")}</div></div>', unsafe_allow_html=True)
st.dataframe(df, use_container_width=True)
st.write(f"**{t('n')}:** {len(df)}")

# ---------------------------
# choose columns for analysis (chips) - below preview
# ---------------------------
numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
default_cols = []
for c in [age_col, "X_total", "Y_total"]:
    if c is not None and c in numeric_cols:
        default_cols.append(c)
default_cols += [c for c in X_cols[:6] if c in numeric_cols]
default_cols += [c for c in Y_cols[:6] if c in numeric_cols]
seen = set()
default_cols = [x for x in default_cols if not (x in seen or seen.add(x))]

selected_cols = st.multiselect(t("choose_cols"), options=numeric_cols, default=default_cols)

# ---------------------------
# 2. descriptive stats
# ---------------------------
st.write("")
st.markdown(f'<div class="card"><div class="card-title">{t("desc")}</div></div>', unsafe_allow_html=True)


def descriptive_table(data: pd.DataFrame, cols):
    if not cols:
        return pd.DataFrame()
    stats = data[cols].agg(["count", "mean", "median", "min", "max", "std"]).T
    modes = []
    for c in cols:
        m = data[c].mode(dropna=True)
        modes.append(m.iloc[0] if len(m) > 0 else np.nan)
    stats["mode"] = modes
    stats = stats[["count", "mean", "median", "mode", "min", "max", "std"]]
    return stats


desc_df = descriptive_table(df, selected_cols)
if len(desc_df) > 0:
    st.dataframe(desc_df, use_container_width=True)
else:
    st.info(t("no_cols"))

# ---------------------------
# 3. charts: bar + histogram
# ---------------------------
st.write("")
st.markdown(f'<div class="card"><div class="card-title">{t("dist")}</div></div>', unsafe_allow_html=True)


def plot_bar_counts(series: pd.Series, title: str):
    s = series.dropna()
    vc = s.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    ax.barh(vc.index.astype(str), vc.values)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("frequency")
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def plot_hist(series: pd.Series, title: str):
    s = series.dropna()
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    bins = 5 if s.nunique() <= 7 else 10
    ax.hist(s, bins=bins, edgecolor="black", alpha=0.85)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel(title)
    ax.set_ylabel("frequency")
    fig.tight_layout()
    return fig


X_set = [c for c in X_cols if c in selected_cols]
Y_set = [c for c in Y_cols if c in selected_cols]
OTHER_set = [c for c in selected_cols if c not in set(X_set + Y_set)]


def render_grid(figs, cols_per_row=3):
    if not figs:
        return
    rows = (len(figs) + cols_per_row - 1) // cols_per_row
    idx = 0
    for _ in range(rows):
        cols = st.columns(cols_per_row)
        for j in range(cols_per_row):
            if idx >= len(figs):
                break
            with cols[j]:
                st.pyplot(figs[idx], use_container_width=True)
            idx += 1


if X_set:
    st.markdown('<div class="card"><div class="card-title">📊 grafik batang (grup x)</div></div>', unsafe_allow_html=True)
    render_grid([plot_bar_counts(df[c], str(c)) for c in X_set], cols_per_row=3)

    st.markdown('<div class="card"><div class="card-title">📈 histogram (grup x)</div></div>', unsafe_allow_html=True)
    render_grid([plot_hist(df[c], str(c)) for c in X_set], cols_per_row=3)

if Y_set:
    st.markdown('<div class="card"><div class="card-title">📊 grafik batang (grup y)</div></div>', unsafe_allow_html=True)
    render_grid([plot_bar_counts(df[c], str(c)) for c in Y_set], cols_per_row=3)

    st.markdown('<div class="card"><div class="card-title">📈 histogram (grup y)</div></div>', unsafe_allow_html=True)
    render_grid([plot_hist(df[c], str(c)) for c in Y_set], cols_per_row=3)

if OTHER_set:
    st.markdown(f'<div class="card"><div class="card-title">{t("bar_other")}</div></div>', unsafe_allow_html=True)
    render_grid([plot_bar_counts(df[c], str(c)) for c in OTHER_set], cols_per_row=2)

    st.markdown(f'<div class="card"><div class="card-title">{t("hist_other")}</div></div>', unsafe_allow_html=True)
    render_grid([plot_hist(df[c], str(c)) for c in OTHER_set], cols_per_row=2)

# ---------------------------
# 4. association analysis
# ---------------------------
st.write("")
st.markdown(f'<div class="card"><div class="card-title">{t("assoc")}</div></div>', unsafe_allow_html=True)

var_dict = {"X_total": df["X_total"], "Y_total": df["Y_total"]}
for i, c in enumerate(X_cols, start=1):
    var_dict[f"X{i}"] = df[c]
for i, c in enumerate(Y_cols, start=1):
    var_dict[f"Y{i}"] = df[c]
if age_col is not None:
    var_dict[age_col] = df[age_col]

var_keys = list(var_dict.keys())
left, right = st.columns(2)
with left:
    var1_name = st.selectbox(t("var1"), var_keys, index=0)
with right:
    var2_name = st.selectbox(t("var2"), var_keys, index=1 if len(var_keys) > 1 else 0)

x_series = pd.to_numeric(var_dict[var1_name], errors="coerce")
y_series = pd.to_numeric(var_dict[var2_name], errors="coerce")
both_numeric = (x_series.notna().sum() > 0) and (y_series.notna().sum() > 0)

st.markdown(f'<div class="card"><div class="card-title">{t("dtype")}</div></div>', unsafe_allow_html=True)
st.markdown(f"<div class='card'><div class='muted'><b>{var1_name}:</b></div><div class='kv'>Numeric</div></div>", unsafe_allow_html=True)
st.markdown(f"<div class='card'><div class='muted'><b>{var2_name}:</b></div><div class='kv'>Numeric</div></div>", unsafe_allow_html=True)

if both_numeric:
    st.markdown(f"<div class='box box-green big'>{t('both_numeric')}</div>", unsafe_allow_html=True)
else:
    st.markdown(f"<div class='box box-red big'>{t('not_numeric')}</div>", unsafe_allow_html=True)


def strength_label_id(abs_r: float) -> str:
    if abs_r < 0.2:
        return "tidak ada korelasi"
    if abs_r < 0.4:
        return "korelasi lemah"
    if abs_r < 0.6:
        return "korelasi sedang"
    if abs_r < 0.8:
        return "korelasi kuat"
    return "korelasi sangat kuat"


def strength_label_en(abs_r: float) -> str:
    if abs_r < 0.2:
        return "no correlation"
    if abs_r < 0.4:
        return "weak correlation"
    if abs_r < 0.6:
        return "moderate correlation"
    if abs_r < 0.8:
        return "strong correlation"
    return "very strong correlation"


def direction_id(r: float) -> str:
    if r > 0:
        return "positif"
    if r < 0:
        return "negatif"
    return "mendekati nol"


def direction_en(r: float) -> str:
    if r > 0:
        return "positive"
    if r < 0:
        return "negative"
    return "near zero"


def long_conclusion(lang: str, method: str, r_val: float, p_val: float, v1: str, v2: str, n_used: int) -> str:
    abs_r = float(abs(r_val))
    if lang == "id":
        kekuatan = strength_label_id(abs_r)
        arah = direction_id(r_val)
        signif = "signifikan" if p_val < 0.05 else "tidak signifikan"
        implikasi = (
            "secara praktis, hasil ini berarti perubahan pada variabel pertama tidak diikuti pola perubahan yang konsisten pada variabel kedua."
            if abs_r < 0.2 else
            "secara praktis, ada kecenderungan pola hubungan, namun kekuatannya tidak besar sehingga perlu hati-hati dalam interpretasi."
        )
        return (
            f"berdasarkan perhitungan **{method}**, hubungan antara **{v1}** dan **{v2}** menghasilkan koefisien korelasi "
            f"(**r/rho = {r_val:.4f}**) dengan **p-value = {p_val:.4f}** (jumlah data yang dianalisis: **n = {n_used}**). "
            f"nilai koefisien tersebut menunjukkan arah hubungan **{arah}**, dengan kategori kekuatan **{kekuatan}**. "
            f"karena p-value {('lebih kecil' if p_val < 0.05 else 'lebih besar atau sama')} dari 0.05, maka hubungan ini **{signif}** "
            f"pada taraf signifikansi 5%. {implikasi} "
            f"catatan: korelasi tidak membuktikan sebab-akibat; hasil ini hanya menggambarkan keterkaitan pola antar variabel pada data survei."
        )
    else:
        strength = strength_label_en(abs_r)
        direction = direction_en(r_val)
        signif = "statistically significant" if p_val < 0.05 else "not statistically significant"
        implication = (
            "practically, this suggests there is no consistent pattern of change between the two variables in this sample."
            if abs_r < 0.2 else
            "practically, there may be a pattern, but the relationship is not strong; interpret with caution."
        )
        return (
            f"based on **{method}**, the relationship between **{v1}** and **{v2}** yields a correlation coefficient "
            f"(**r/rho = {r_val:.4f}**) with **p-value = {p_val:.4f}** (analyzed sample size: **n = {n_used}**). "
            f"the coefficient indicates a **{direction}** direction with **{strength}** strength. "
            f"since the p-value is {('below' if p_val < 0.05 else 'at or above')} 0.05, the relationship is **{signif}** at the 5% level. "
            f"{implication} note: correlation does not imply causation; it only describes association patterns in the survey data."
        )


if st.button(t("run")) and both_numeric:
    x = x_series.dropna()
    y = y_series.dropna()

    # align lengths (simple safe approach)
    n = min(len(x), len(y))
    x = x.iloc[:n]
    y = y.iloc[:n]

    st.write("")
    st.markdown(f'<div class="card"><div class="card-title">{t("normality")}</div></div>', unsafe_allow_html=True)

    # shapiro
    try:
        stat_x, p_x = shapiro(x)
        stat_y, p_y = shapiro(y)
    except Exception:
        stat_x, p_x = np.nan, 0.0
        stat_y, p_y = np.nan, 0.0

    ok_x = (p_x > 0.05) if not np.isnan(p_x) else False
    ok_y = (p_y > 0.05) if not np.isnan(p_y) else False

    bx1 = "box-green" if ok_x else "box-red"
    bx2 = "box-green" if ok_y else "box-red"

    st.markdown(
        f"""
<div class="box {bx1}">
  <div class="kv"><b>{var1_name}</b></div>
  <div>p = {p_x:.4f}</div>
  <div><b>{"✓ data cenderung normal" if st.session_state.lang=="id" else "✓ data looks normal"}</b></div>
</div>
""".replace("✓ data cenderung normal", "✓ data cenderung normal" if ok_x else "✗ data tidak normal")
         .replace("✓ data looks normal", "✓ data looks normal" if ok_x else "✗ data is not normal"),
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
<div class="box {bx2}">
  <div class="kv"><b>{var2_name}</b></div>
  <div>p = {p_y:.4f}</div>
  <div><b>{"✓ data cenderung normal" if st.session_state.lang=="id" else "✓ data looks normal"}</b></div>
</div>
""".replace("✓ data cenderung normal", "✓ data cenderung normal" if ok_y else "✗ data tidak normal")
         .replace("✓ data looks normal", "✓ data looks normal" if ok_y else "✗ data is not normal"),
        unsafe_allow_html=True,
    )

    both_normal = (ok_x and ok_y)

    if both_normal:
        st.markdown(f"<div class='box box-yellow'>{t('normal_note')}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='box box-yellow'>{t('not_normal_note')}</div>", unsafe_allow_html=True)

    # correlations
    try:
        r_pearson, p_pearson = pearsonr(x, y)
    except Exception:
        r_pearson, p_pearson = np.nan, np.nan

    rho_spear, p_spear = spearmanr(x, y)

    recommended = "Pearson" if both_normal and not np.isnan(r_pearson) else "Spearman"
    r_val = r_pearson if recommended == "Pearson" else rho_spear
    p_val = p_pearson if recommended == "Pearson" else p_spear

    st.write("")
    st.markdown(f'<div class="card"><div class="card-title">{t("corr_result")}</div></div>', unsafe_allow_html=True)

    st.markdown(
        f"""
<div class="box box-blue">
  <div class="big">{recommended.upper()}</div>
  <div class="kv">{"r" if recommended=="Pearson" else "rho"} = {r_val:.4f}</div>
  <div class="kv">p-value = {p_val:.4f}</div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.write("")
    st.markdown(f'<div class="card"><div class="card-title">{t("conclusion")}</div></div>', unsafe_allow_html=True)
    concl = long_conclusion(st.session_state.lang, recommended, float(r_val), float(p_val), var1_name, var2_name, n)
    st.markdown(f"<div class='box box-green'>{concl}</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown(f'<div class="card"><div class="card-title">{t("scatter")}</div></div>', unsafe_allow_html=True)

    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.scatter(x, y, alpha=0.9)
    ax.set_xlabel(var1_name)
    ax.set_ylabel(var2_name)

    label_strength = strength_label_id(abs(float(r_val))) if st.session_state.lang == "id" else strength_label_en(abs(float(r_val)))
    ttl = f"grafik sebaran: {var1_name} vs {var2_name}\n({recommended.upper()} r = {float(r_val):.4f}, p = {float(p_val):.4f})"
    if st.session_state.lang == "en":
        ttl = f"scatter plot: {var1_name} vs {var2_name}\n({recommended.upper()} r = {float(r_val):.4f}, p = {float(p_val):.4f})"
    ax.set_title(ttl, fontsize=11, fontweight="bold")

    ax.text(
        0.02,
        0.95,
        f"{'kekuatan' if st.session_state.lang=='id' else 'strength'}: {label_strength}",
        transform=ax.transAxes,
        fontsize=9,
        va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.85", alpha=0.9),
    )

    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)

elif not both_numeric:
    st.warning(t("not_numeric"))
