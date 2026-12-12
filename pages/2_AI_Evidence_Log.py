"""AI Evidence Log, published inside the engine so it has a public link: <app url>/AI_Evidence_Log"""
from pathlib import Path

import altair as alt
import streamlit as st

from engine import analysis as an

st.set_page_config(page_title="AI Evidence Log", layout="wide")
st.title("AI Evidence Log: Urban Company 90-day repeat booking")

text = (Path(__file__).resolve().parent.parent / "docs" / "AI_Evidence_Log.md").read_text(encoding="utf-8")
before_formula, rest = text.split("@@FORMULA@@", 1)
before_chart, after_chart = rest.split("@@CHART@@", 1)

st.markdown(before_formula)
st.latex(r"\text{score} = \text{reach}_{\text{corrected}} \times \text{in\_scope} \times \text{confidence}")
st.markdown(before_chart)

# Raw vs corrected share of the leading themes, computed live from the coded pilot dataset
try:
    themes = an.theme_table(an.load_items())
    themes = themes[(themes["raw_share"] > 0.03) | (themes["blended_reach"] > 0.03)]
    long = themes.melt(id_vars=["theme"], value_vars=["raw_share", "blended_reach"], var_name="view", value_name="share")
    long["view"] = long["view"].map({"raw_share": "Raw share of posts", "blended_reach": "Bias-corrected reach"})
    chart = alt.Chart(long).mark_bar().encode(
        y=alt.Y("theme:N", sort=themes["theme"].tolist(), title=None, axis=alt.Axis(labelLimit=320)),
        x=alt.X("share:Q", axis=alt.Axis(format="%"), title=None),
        color=alt.Color("view:N", scale=alt.Scale(domain=["Raw share of posts", "Bias-corrected reach"],
                                                  range=["#8a8a8a", "#0072B2"]), title=None),
        yOffset="view:N")
    st.altair_chart(chart, width="stretch")
    st.caption("Pilot dataset, 59 customer-voice posts, coded December 2026. Grey: raw share of posts. "
               "Blue: corrected for who posts. Live version in the engine's Insights tab.")
except Exception:
    st.caption("Chart: see the engine's Insights tab (raw vs corrected share of each theme).")

st.markdown(after_chart)
