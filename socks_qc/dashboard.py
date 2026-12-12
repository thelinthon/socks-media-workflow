"""Local-only Streamlit prototype. No external API or automatic execution."""
import json
import streamlit as st
from socks_qc.agent import dispatch,TOOLS
st.title("Socks Media Intelligence — local alpha")
st.caption("Synthetic data only. No production authorization.")
task=st.selectbox("Task",list(TOOLS))
upload=st.file_uploader("Normalized JSON arguments",type=["json"])
if st.button("Run selected tool"):
    if upload is None or upload.size>5_000_000:
        st.error("Missing or oversized input")
    else:
        try:
            result=dispatch(task,json.loads(upload.getvalue()))
            st.json(json.loads(json.dumps(result,default=str)))
        except (ValueError,TypeError,KeyError):
            st.error("Invalid input")
