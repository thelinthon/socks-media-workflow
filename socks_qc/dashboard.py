import json
import streamlit as st
from socks_qc.agent import TOOLS
from socks_qc.product import run,EXTRA
from socks_qc.profile import update,FIELDS
from socks_qc.provider import suggest
st.title("Socks Media Intelligence — local alpha")
st.caption("Synthetic data only; no production authorization.")
with st.expander("Audience profile"):
    profile=st.session_state.get("profile",{})
    answers={k:st.text_input(k,str(profile.get(k,""))) for k in FIELDS}
    confirm=st.checkbox("Planner confirms audience scope")
    if st.button("Update profile"):
        try:
            result=update(profile,answers,confirm)
            st.session_state["profile"]=result["profile"]
            st.json(result)
        except ValueError: st.error("Invalid profile")
with st.expander("Optional AI routing"):
    request=st.text_input("Synthetic task description")
    consent=st.checkbox("Send this description to OpenAI")
    if st.button("Suggest task"):
        try: st.json(suggest(request,consent))
        except Exception: st.error("Routing unavailable")
task=st.selectbox("Task",list(TOOLS)+list(EXTRA))
args=st.text_area("JSON arguments","{}")
uploads={}
for slot in EXTRA.get(task,()):
    f=st.file_uploader(slot,type=["pptx"] if slot=="deck" else ["xlsx","xlsb"],key=task+slot)
    if f is not None: uploads[slot]=(f.name,f.getvalue())
if st.button("Run selected tool"):
    try:
        if len(args)>5_000_000: raise ValueError("oversized")
        st.json(json.loads(json.dumps(run(task,json.loads(args),uploads),default=str)))
    except Exception: st.error("Invalid input")
