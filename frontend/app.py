import streamlit as st
import httpx

st.set_page_config(page_title="Supplier Risk Intelligence", page_icon="🔍", layout="wide")

st.title("🔍 B2B Supplier Risk Intelligence")
st.caption("Powered by Claude + custom MCP server")

col1, col2 = st.columns([3, 1])

with col1:
    query = st.text_area(
        "Assessment request",
        placeholder="Assess Shoprite Holdings before we sign a R2M supply contract",
        height=80,
    )

with col2:
    st.write("")
    st.write("")
    run = st.button("Run Assessment", type="primary", use_container_width=True)

if run and query:
    with st.spinner("Agent running... calling MCP tools"):
        try:
            response = httpx.post(
                "http://localhost:8000/assess",
                json={"query": query},
                timeout=120.0,
            )
            response.raise_for_status()
            report = response.json()["report"]
            
            st.divider()
            st.markdown("### Risk Brief")
            st.markdown(report)
        except Exception as e:
            st.error(f"Error: {e}")
elif run:
    st.warning("Enter an assessment request first.")