"""UI helpers: theme CSS (Quicksand + pastel), number formatting, pastel charts and the Lottie loader."""
import html
import json
import pathlib
import re

import altair as alt
import pandas as pd
import streamlit as st

PASTEL = ["#86CDB2", "#F9D77E", "#AFC8F2", "#F4B8C8", "#C9B8EC", "#F6BD8F", "#A9DDE0", "#BDB5AE"]
INK = "#10241C"
FONT_URL = "https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;600;700&display=swap"
LOADER_PATH = pathlib.Path(__file__).parent / "assets" / "loader.json"

CSS = """
<style>
@import url('__FONT_URL__');

html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp textarea, .stApp button, .stApp a, .stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"], .stApp [data-baseweb="select"] div, .stApp [data-testid="stToast"] {
  font-family: 'Quicksand', sans-serif !important;
}
.stApp { background: #F9FBFE; color: __INK__; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: #EAF3FB; border-right: 1px solid #DAE8F4; }

/* sidebar brand */
.brand { display: flex; align-items: center; gap: .6rem; margin: .4rem 0 .2rem; }
.brand-ico { font-size: 2.3rem; line-height: 1; }
.brand-name { font-size: 2.15rem; font-weight: 700; line-height: 1.05; color: #2B4A66; letter-spacing: -.5px; }
.brand-sub { color: #6B8299; font-size: .98rem; font-weight: 500; margin: 0 0 .6rem 0; }

/* hero */
.hero-title { font-size: 2.6rem; font-weight: 700; line-height: 1.15; color: __INK__; margin: .2rem 0 .5rem; letter-spacing: -.5px; }
.hero-title .grad { background: linear-gradient(90deg, #5FA8DC, #F08FA0); -webkit-background-clip: text;
                    background-clip: text; -webkit-text-fill-color: transparent; }
.hero-sub { color: #6B8299; font-size: 1.05rem; font-weight: 500; margin-bottom: 1.2rem; }

/* sample question chips + all secondary buttons */
.stApp [data-testid="stBaseButton-secondary"] {
  border-radius: 999px; border: 1px solid #CFE3F3; background: #FFFFFF; color: #35566F; font-weight: 600;
  height: auto; min-height: 2.6rem; padding: .5rem 1.1rem; line-height: 1.3; transition: all .15s ease;
  box-shadow: 0 1px 2px rgba(60, 100, 140, .06);
}
.stApp [data-testid="stBaseButton-secondary"] p { white-space: normal; text-align: center; }
.stApp [data-testid="stBaseButton-secondary"]:hover { background: #E4F1FA; border-color: #8ECAE6; color: #24465F; transform: translateY(-1px); }

/* chat */
[data-testid="stChatMessage"] { background: rgba(255,255,255,.78); border: 1px solid #E1ECF6; border-radius: 18px;
                                 padding: 1rem 1.3rem; box-shadow: 0 2px 8px rgba(80, 120, 160, .05); }
[data-testid="stChatInput"] { border-radius: 20px; }
[data-testid="stExpander"] { border-radius: 14px; border-color: #E1ECF6; background: rgba(255,255,255,.6); }

/* loader */
.loading-text { text-align: center; color: #6B8299; font-weight: 600; margin-top: -.6rem; }
.loading-sub { text-align: center; color: #98A9B9; font-size: .9rem; margin-top: .1rem; }

/* emerald + amber */
.stApp { background: radial-gradient(900px 500px at 100% 0%, #FEF3C7 0%, rgba(254,243,199,0) 60%), #FBFAF5; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #ECF7F0 0%, #F7FBF4 100%); border-right: 1px solid #D5E8DC; }
.brand-name { color: #064E3B; } .brand-sub { color: #4B6B5C; }
.stApp [data-testid="stBaseButton-secondary"] { background: #FFFFFF; border: 1px solid #DCE8E0; color: #10241C; border-radius: 14px;
  box-shadow: 0 2px 8px rgba(6,78,59,.06); transition: all .18s ease; }
.stApp [data-testid="stBaseButton-secondary"]:hover { border-color: #F59E0B; color: #064E3B; background: #FFFBEB; transform: translateY(-3px);
  box-shadow: 0 10px 22px rgba(6,78,59,.14); }
.stApp [class*="st-key-sample_"] button { min-height: 4.2rem; }
[data-testid="stChatMessage"] { background: #FFFFFF; border: 1px solid #DCE8E0; border-radius: 18px; box-shadow: 0 8px 26px rgba(6,78,59,.07); }
[data-testid="stAlertContainer"] { background: #F0F8F3; border-left: 4px solid #047857; }
[data-testid="stAlertContainer"] p, [data-testid="stAlertContainer"] strong { color: #10241C !important; }

/* hero with a small wind farm */
.eh { position: relative; overflow: hidden; border-radius: 24px; padding: 1.8rem 2rem 1.5rem; margin-bottom: .9rem; color: #FFFFFF;
  background: radial-gradient(420px 260px at 92% 0%, rgba(251,191,36,.55), rgba(251,191,36,0) 70%), linear-gradient(120deg, #022C22 0%, #065F46 55%, #047857 100%);
  box-shadow: 0 18px 40px rgba(2,44,34,.25); }
.eh-title { font-size: 2.5rem; font-weight: 700; line-height: 1.15; max-width: 70%; color: #FFFFFF; }
.eh-title span { background: linear-gradient(90deg, #FDE68A, #F59E0B); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.stApp .eh-sub { color: #CDE9DC; margin: .4rem 0 1.2rem; max-width: 66%; }
.eh-art { position: absolute; right: 1.2rem; top: .6rem; width: 230px; height: 160px; }
.eh-rotor { animation: spin 7s linear infinite; transform-box: view-box; }
.eh-sun { animation: pulse 3.5s ease-in-out infinite; transform-origin: 190px 38px; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes pulse { 50% { transform: scale(1.12); opacity: .85; } }
.eh-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: .7rem; position: relative; }
.eh-kpi { background: rgba(255,255,255,.11); border: 1px solid rgba(255,255,255,.2); border-radius: 16px; padding: .75rem 1rem; }
.eh-kpi b { display: block; font-size: 1.75rem; color: #FDE68A; line-height: 1.2; }
.eh-kpi small { color: #D6EFE3; font-size: .85rem; }

/* world electricity mix bar */
.mix { background: #FFFFFF; border: 1px solid #DCE8E0; border-radius: 18px; padding: .9rem 1.1rem; margin-bottom: 1.1rem; }
.mix-title { font-weight: 700; color: #064E3B; margin-bottom: .5rem; }
.mix-bar { display: flex; height: 26px; border-radius: 13px; overflow: hidden; animation: grow 1.4s ease-out; }
.mix-bar div { height: 100%; }
.mix-legend { display: flex; flex-wrap: wrap; gap: .2rem 1rem; margin-top: .55rem; font-size: .85rem; color: #4B6B5C; }
.mix-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: .35rem; }
@keyframes grow { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }

/* highlight card above each answer */
.hl { display: flex; align-items: center; gap: 1.1rem; border-radius: 18px; padding: .9rem 1.3rem; margin: .2rem 0 .8rem;
  background: linear-gradient(115deg, #064E3B, #047857); animation: rise .6s ease-out; }
.hl b { font-size: 2.1rem; color: #FDE68A; white-space: nowrap; line-height: 1.1; }
.stApp .hl span { color: #FFFFFF; font-size: 1.02rem; }
@keyframes rise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
@media (max-width: 900px) { .eh-art { display: none; } .eh-title, .stApp .eh-sub { max-width: 100%; } }
@media (prefers-reduced-motion: reduce) { .eh-rotor, .eh-sun, .mix-bar, .hl { animation: none; } }
</style>
"""


def inject_css() -> None:
    st.markdown(CSS.replace("__FONT_URL__", FONT_URL).replace("__INK__", INK), unsafe_allow_html=True)


def brand_sidebar(sub: str = "text-to-SQL") -> None:
    st.markdown('<div class="brand"><span class="brand-ico">⛽</span><span class="brand-name">Energy BI Agent</span></div>'
                f'<div class="brand-sub">{html.escape(sub)}</div>', unsafe_allow_html=True)


def _turbine(x: int, y: int, size: float, seconds: int) -> str:
    blade = "M0 0 C 4 -8 5 -30 1 -46 C -3 -30 -4 -10 0 0 Z"
    blades = "".join(f'<path d="{blade}" fill="#ECFDF5" transform="rotate({a})"/>' for a in (0, 120, 240))
    return (f'<g transform="translate({x} {y}) scale({size})"><path d="M-2 0 L-4 95 L4 95 L2 0 Z" fill="#A7F3D0"/>'
            f'<g transform="scale(1)"><g class="eh-rotor" style="animation-duration:{seconds}s;transform-box:fill-box;transform-origin:center">'
            f'<circle r="47" fill="none"/>{blades}</g></g><circle r="4.5" fill="#FDE68A"/></g>')


def hero(prefix: str, highlight: str, tiles: list[tuple[str, str]]) -> None:
    art = ('<svg class="eh-art" viewBox="0 0 230 160" aria-hidden="true">'
           '<circle class="eh-sun" cx="190" cy="38" r="22" fill="#FBBF24"/>'
           + _turbine(62, 66, 1.0, 7) + _turbine(132, 92, 0.7, 5) + '</svg>')
    cards = "".join(f'<div class="eh-kpi"><b>{html.escape(v)}</b><small>{html.escape(label)}</small></div>' for v, label in tiles)
    block = (f'<div class="eh">{art}<div class="eh-title">{html.escape(prefix)} <span>{html.escape(highlight)}</span>?</div>'
             '<div class="eh-sub">Ask in plain English. The agent writes the SQL, runs it, and shows you the answer.</div>'
             f'<div class="eh-kpis">{cards}</div></div>')
    st.markdown(block, unsafe_allow_html=True)


def mix_bar(title: str, parts: list[tuple[str, float, str]]) -> None:
    """One stacked bar: parts = (name, share in percent, colour)."""
    bar = "".join(f'<div style="width:{p:.2f}%;background:{c}" title="{html.escape(n)} {p:.1f}%"></div>' for n, p, c in parts)
    legend = "".join(f'<span><i style="background:{c}"></i>{html.escape(n)} {p:.1f}%</span>' for n, p, c in parts)
    st.markdown(f'<div class="mix"><div class="mix-title">{html.escape(title)}</div><div class="mix-bar">{bar}</div>'
                f'<div class="mix-legend">{legend}</div></div>', unsafe_allow_html=True)


_UNITS = (("_twh", "TWh"), ("_pct", "%"), ("gco2_kwh", "gCO2/kWh"), ("_kwh", "kWh"))


SOURCE_COLOURS = {"coal": "#BDB5AE", "gas": "#F6BD8F", "oil": "#DDA7A0", "nuclear": "#AFC8F2", "hydro": "#86CDB2", "wind": "#A9DDE0", "solar": "#F9D77E", "biofuel": "#C3D99A", "other_renewables": "#DCE9A8"}        # same colours as the mix bar


def _unit_of(col: str) -> str:
    return next((u for end, u in _UNITS if col.endswith(end)), "")


def _label(col: str) -> str:
    return re.sub(r"_(twh|pct|gco2_kwh|kwh)$", "", col).replace("_", " ")


def _amount(v: float, unit: str) -> str:
    return fmt_num(v) + ("%" if unit == "%" else f" {unit}" if unit else "")


def highlight(df: pd.DataFrame) -> tuple[str, str] | None:
    """(big figure, sentence) computed from the result itself, only for the shapes where it cannot mislead. None = show nothing."""
    if len(df) < 3 or df.shape[1] < 2 or df.iloc[:, 0].isna().any():
        return None
    first, x = str(df.columns[0]), df.iloc[:, 0]
    nums = [str(c) for c in df.columns[1:] if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])]
    if not nums:
        return None
    if first == "year" and x.is_unique and x.is_monotonic_increasing:          # one row per year, oldest first
        sources = [c for c in nums if c in _SOURCES]
        if len(sources) >= 2:
            change = {c: df[c].iloc[-1] - df[c].iloc[0] for c in sources if pd.notna(df[c].iloc[-1]) and pd.notna(df[c].iloc[0])}
            if not change:
                return None
            top = max(change, key=lambda c: abs(change[c]))
            word = "rose" if change[top] >= 0 else "fell"
            return (f"{change[top]:+,.0f} TWh", f"Biggest change in this result: {_label(top)} {word} between {x.iloc[0]} and {x.iloc[-1]}.")
        if len(nums) == 1 and len(df.columns) == 2:
            c, a, b = nums[0], df[nums[0]].iloc[0], df[nums[0]].iloc[-1]
            if pd.isna(a) or pd.isna(b):
                return None
            unit = _unit_of(c)
            big = f"{b - a:+.1f} pts" if unit == "%" else f"{(b - a) / a * 100:+,.0f}%" if a > 0 else f"{b - a:+,.1f}"
            return big, f"{_label(c).capitalize()}: {_amount(a, unit)} in {x.iloc[0]}, {_amount(b, unit)} in {x.iloc[-1]}."
        return None
    if pd.api.types.is_numeric_dtype(x) or not x.is_unique:
        return None
    c = nums[0]
    v = df[c]
    if v.isna().any() or v.iloc[0] == v.iloc[1]:
        return None
    if v.is_monotonic_decreasing:
        word = "highest"
    elif v.is_monotonic_increasing:
        word = "lowest"
    else:
        return None
    unit = _unit_of(c)
    return _amount(v.iloc[0], unit), f"{x.iloc[0]} has the {word} {_label(c)} value in this result. Next: {x.iloc[1]}, {_amount(v.iloc[1], unit)}."


def show_highlight(df: pd.DataFrame) -> None:
    found = highlight(df)
    if found:
        st.markdown(f'<div class="hl"><b>{html.escape(found[0])}</b><span>{html.escape(found[1])}</span></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ numbers
def fmt_num(v) -> str:
    """Thousands separators with a sensible number of decimals (9,082,359 / 1,234.5 / 12.34 / 0.231)."""
    if v is None or pd.isna(v):
        return "–"
    a = abs(v)
    if a >= 1000:
        return f"{v:,.0f}"
    if a >= 10:
        return f"{v:,.1f}"
    if a >= 1:
        return f"{v:,.2f}"
    return f"{v:.3f}"


_ID_LIKE = re.compile(r"year|yr|(^|_)id$|^id$|code|licen[cs]e", re.I)


def style_df(df: pd.DataFrame):
    """pandas Styler: commas in numbers, plain dates; years and ids are left alone (2025, not 2,025)."""
    fmts = {}
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_bool_dtype(s):
            continue
        if pd.api.types.is_datetime64_any_dtype(s):
            fmts[c] = lambda v: "–" if pd.isna(v) else f"{v:%Y-%m-%d}"
        elif pd.api.types.is_integer_dtype(s):
            if _ID_LIKE.search(str(c)) or (len(s) and s.between(1900, 2100).all()):
                continue
            fmts[c] = lambda v: f"{v:,.0f}"
        elif pd.api.types.is_float_dtype(s):
            fmts[c] = fmt_num
    return df.style.format(fmts, na_rep="–")


# ------------------------------------------------------------------ charts
_SOURCES = {f"{x}_twh" for x in ("coal", "gas", "oil", "nuclear", "hydro", "wind", "solar", "biofuel", "other_renewables")}
_TOTALS = {"generation_twh", "demand_twh", "fossil_twh", "renewables_twh", "low_carbon_twh"}


def chart_columns(cols: list[str]) -> list[str]:
    """Never put different units on one axis, and for a mix show the sources rather than the totals on top of them."""
    cols = [str(c) for c in cols]
    plain = [c for c in cols if not (c.endswith("_pct") or "share" in c)]
    cols = plain or cols                                  # percentages are only charted when there is nothing else
    twh = [c for c in cols if c.endswith("_twh")]
    if len(twh) >= 2:
        cols = twh
    if len(_SOURCES & set(cols)) >= 2:
        cols = [c for c in cols if c not in _TOTALS]
    return cols


def pastel_chart(df: pd.DataFrame):
    """Pastel Altair chart: area for time series, bars otherwise (horizontal when labels are long). None = not chartable."""
    if df.shape[1] < 2 or not (2 <= len(df) <= 200):
        return None
    # long format (category, year, value) -> pivot to one column per category so each country becomes one line
    if df.shape[1] == 3 and pd.api.types.is_numeric_dtype(df.iloc[:, 0]) and df.iloc[:, 1].map(lambda v: isinstance(v, str)).all() \
            and not pd.api.types.is_datetime64_any_dtype(df.iloc[:, 0]) and df.iloc[:, 0].between(1900, 2100).all():
        df = df.iloc[:, [1, 0, 2]]          # (year, category, value) -> (category, year, value)
    if df.shape[1] == 3 and not pd.api.types.is_numeric_dtype(df.iloc[:, 0]) and pd.api.types.is_integer_dtype(df.iloc[:, 1]) \
            and df.iloc[:, 1].between(1900, 2100).all() and pd.api.types.is_numeric_dtype(df.iloc[:, 2]):
        c, y, v = df.columns
        df = df.pivot_table(index=y, columns=c, values=v, aggfunc="first").reset_index()
        df.columns = [str(x) for x in df.columns]
    xcol = df.columns[0]
    ycols = [c for c in df.columns[1:] if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])]
    if not ycols:
        return None
    ycols = chart_columns(ycols)
    if not all(c.endswith(("_twh", "_pct")) for c in ycols):      # unknown units: keep only series of a similar scale
        lead = float(df[ycols[0]].abs().max() or 0)
        ycols = [c for c in ycols if lead == 0 or 0.05 <= float(df[c].abs().max() or 0) / lead <= 20]
    ycols = ycols[:8]
    is_time = pd.api.types.is_datetime64_any_dtype(df[xcol])
    if not is_time and pd.api.types.is_numeric_dtype(df[xcol]) and not df[xcol].between(1900, 2100).all():
        return None   # numeric x that is not a year: a bar chart would be meaningless
    year_axis = (not is_time and pd.api.types.is_integer_dtype(df[xcol]) and len(df) >= 6)   # integer years -> time series
    if year_axis:
        is_time, xs = True, pd.to_datetime(df[xcol].astype(str), format="%Y")
    else:
        xs = df[xcol].astype("string") if not is_time else df[xcol]
    long = pd.concat([pd.DataFrame({"x": xs, "metric": str(c), "value": df[c].astype(float)}) for c in ycols],
                     ignore_index=True)
    multi = len(ycols) > 1
    names = [str(c) for c in ycols]
    if all(c.removesuffix("_twh") in SOURCE_COLOURS for c in names):     # a source keeps one colour everywhere
        scale = alt.Scale(domain=names, range=[SOURCE_COLOURS[c.removesuffix("_twh")] for c in names])
    else:
        scale = alt.Scale(range=PASTEL)
    color = alt.Color("metric:N", scale=scale, legend=alt.Legend(title=None, orient="bottom") if multi else None)
    value_axis = alt.Axis(format=",.2~f", title=None, grid=True, gridColor="#EAF0F6", domain=False, ticks=False,
                          labelColor="#6B8299", labelFontSize=12)
    tip = [alt.Tooltip("x:T" if is_time else "x:N", title=str(xcol), format="%Y" if year_axis else ""), alt.Tooltip("metric:N", title="series"),
           alt.Tooltip("value:Q", title="value", format=",.2f")]
    base = alt.Chart(long)
    if is_time:
        if multi:       # overlapping areas hide each other: draw lines
            mark = base.mark_line(strokeWidth=3, point={"filled": True, "size": 40}, interpolate="monotone")
        else:
            mark = base.mark_area(line={"strokeWidth": 3}, point={"filled": True, "size": 60}, opacity=0.45,
                                  interpolate="monotone")
        chart = mark.encode(
            x=alt.X("x:T", title=None, axis=alt.Axis(labelColor="#6B8299", grid=False, domain=False, ticks=False, format="%Y" if year_axis else None,
                                              tickCount="year" if year_axis else alt.Undefined)),
            y=alt.Y("value:Q", axis=value_axis, stack=None), color=color, tooltip=tip)
    else:
        horizontal = len(df) <= 15 and xs.str.len().max() > 12
        cat_axis = alt.Axis(title=None, labelColor=INK, labelLimit=260, labelFontSize=12, ticks=False, domain=False,
                            labelAngle=0 if (horizontal or xs.str.len().max() <= 8) else -30)
        if horizontal:
            enc = dict(y=alt.Y("x:N", sort=None, axis=cat_axis), x=alt.X("value:Q", axis=value_axis), color=color, tooltip=tip)
            if multi:
                enc["yOffset"] = alt.YOffset("metric:N")
            chart = base.mark_bar(cornerRadiusTopRight=7, cornerRadiusBottomRight=7).encode(**enc)
        else:
            enc = dict(x=alt.X("x:N", sort=None, axis=cat_axis), y=alt.Y("value:Q", axis=value_axis), color=color, tooltip=tip)
            if multi:
                enc["xOffset"] = alt.XOffset("metric:N")
            chart = base.mark_bar(cornerRadiusTopLeft=7, cornerRadiusTopRight=7).encode(**enc)
    if not is_time and not multi:
        horizontal = len(df) <= 15 and xs.str.len().max() > 12 or "y" in enc and enc["y"].shorthand == "x:N"
        flip = dict(x1=0, x2=1, y1=0, y2=0) if horizontal else dict(x1=0, x2=0, y1=1, y2=0)
        fill = alt.Gradient(gradient="linear", stops=[alt.GradientStop(color="#8FD3B6", offset=0), alt.GradientStop(color="#FBDD8C", offset=1)], **flip)
        enc.pop("color", None)
        bars = base.mark_bar(color=fill, cornerRadiusEnd=8).encode(**enc)
        chart = bars
        if len(df) <= 15:
            where = dict(align="left", dx=6) if horizontal else dict(baseline="bottom", dy=-5)
            chart = bars + base.mark_text(color=INK, fontSize=12, fontWeight=600, **where).encode(
                text=alt.Text("value:Q", format=",.3~s" if long["value"].abs().max() >= 10000 else ",.4~g"), **{k: enc[k] for k in ("x", "y")})
    height = 42 * len(df) + 40 if (not is_time and len(df) <= 15 and xs.str.len().max() > 12) else 340
    return (chart.properties(height=max(height, 200), background="transparent").configure_view(strokeWidth=0)
            .configure(font="Quicksand").configure_legend(labelColor=INK, labelFontSize=12))


# ------------------------------------------------------------------ loader
@st.cache_data
def _loader_json() -> dict:
    return json.loads(LOADER_PATH.read_text(encoding="utf-8"))


def show_loader(placeholder, text: str = "Writing and running SQL…", sub: str = "Free-tier models can take a little while") -> None:
    """Render the Lottie spinner into an st.empty() placeholder; falls back to plain text if streamlit-lottie is missing."""
    with placeholder.container():
        try:
            from streamlit_lottie import st_lottie
            left, mid, right = st.columns([1, 1, 1])
            with mid:
                st_lottie(_loader_json(), height=150, key="sql_loader", quality="low")
        except Exception:
            pass
        st.markdown(f'<div class="loading-text">{text}</div><div class="loading-sub">{sub}</div>', unsafe_allow_html=True)
