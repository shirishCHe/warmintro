import asyncio
import streamlit as st
from dotenv import load_dotenv
load_dotenv()
import brief, produck

st.title("WarmIntro")
st.caption("Sponsor research where every claim has a receipt")
company = st.text_input("Company", "Postman")
event = st.text_input("Your event", "E-Cell student startup summit")
if st.button("Build brief") and company.strip():
    try:
        with st.spinner("Searching APIs..."):
            r = asyncio.run(brief.make_brief(company.strip(), event))
    except produck.AuthError as e:
        st.error(str(e)); st.stop()
    if not r["evidence"]:
        st.warning("No source returned data. See the trace below.")
    for c in r["claims"]:
        st.markdown(f"**{c['claim']}**\n\n> {c['quote']}\n\n[{c['source']}]({c['url']})")
    if r["dropped"]:
        st.info(f"Dropped {r['dropped']} unbacked claim(s); email draft withheld.")
    if r["email"]:
        st.subheader("Draft email (review before sending)"); st.code(r["email"], language=None)
    if not r["claims"]:
        for e in r["evidence"]:
            st.write(f"[{e['source']}]({e['url']}): {e['text'][:200]}")
    with st.expander("Execution trace"):
        st.code("\n".join(r["trace"]))
