import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

API = os.getenv("SHRAMII_API_URL", "http://localhost:8000")
st.set_page_config(page_title="SHRAMII | VOICE AI OPERATIONS", layout="wide")
st.title("SHRAMII | VOICE AI OPERATIONS")
st.caption("DEMO / MOCK MODE · No calls are placed. All customer and appointment data is synthetic.")
page = st.sidebar.radio("Operations", ["Executive Overview", "Call Simulation", "Agent Monitoring", "Technician Scheduling", "Human Escalations", "RAG Knowledge Base", "Analytics"])

def get(path, default=None):
    try:
        r = requests.get(API + path, timeout=3); r.raise_for_status(); return r.json()
    except requests.RequestException as e:
        st.error(f"Backend unavailable at {API}: {e}"); return default

if page == "Executive Overview":
    data = get("/analytics/summary", {})
    a,b,c,d = st.columns(4)
    a.metric("Appointments", data.get("appointments", 0)); b.metric("Waiting list", data.get("waiting_list", 0)); c.metric("Pending escalations", data.get("pending_escalations", 0)); d.metric("Mode", data.get("mode", "offline"))
    st.subheader("Visit status"); st.dataframe(pd.DataFrame([{"Status":k,"Count":v} for k,v in data.get("visit_statuses",{}).items()]), use_container_width=True)
    st.bar_chart(data.get("technician_workload", {}))
elif page == "Call Simulation":
    customers = get("/customers", [])
    if customers:
        with st.form("call"):
            cid = st.selectbox("Customer", customers, format_func=lambda x:f"{x['id']} · {x['name']}")["id"]
            key = st.selectbox("Keypad input", ["1", "2", "3", "7", "No answer"])
            text = st.text_input("Natural language response (Hindi or English)")
            submitted = st.form_submit_button("Simulate text call")
        if submitted:
            result = requests.post(API+"/agents/process", json={"customer_id":cid,"keypad_input":None if key=="No answer" else key,"response_text":text or None,"no_answer":key=="No answer"}, timeout=5).json()
            st.success(result["call"]["message"]); st.json(result)
elif page == "Agent Monitoring":
    st.info("LangGraph flow: calling → detail collection → deterministic decision. Optional LangSmith tracing follows environment configuration.")
    st.json(get("/events", []))
elif page == "Technician Scheduling":
    schedule = get("/schedule/tomorrow", {})
    st.subheader(f"Tomorrow · {schedule.get('date','')}")
    for tech, rows in schedule.get("by_technician",{}).items():
        st.markdown(f"#### {tech}"); st.dataframe(pd.DataFrame(rows), use_container_width=True)
    st.subheader("Waiting list"); st.dataframe(pd.DataFrame(get("/waiting-list", [])), use_container_width=True)
elif page == "Human Escalations":
    items = get("/escalations", [])
    for item in items:
        with st.expander(f"{item['priority'].upper()} · {item['reason']} · {item['customer_id']}"):
            st.write(item["transcript"])
            resolution = st.text_input("Resolution", key=item["id"])
            if st.button("Resolve", key="resolve"+item["id"]):
                requests.post(f"{API}/escalations/{item['id']}/resolve", json={"resolution":resolution}, timeout=5); st.rerun()
elif page == "RAG Knowledge Base":
    query = st.text_input("Ask a service question")
    if query:
        data = {}
        try: data = requests.get(API+"/rag/query",params={"q":query},timeout=5).json()
        except requests.RequestException as e: st.error(str(e))
        st.write(data.get("answer")); st.write("Sources:", data.get("sources", [])); st.write("Human handoff:", data.get("escalated",False))
elif page == "Analytics":
    data = get("/analytics/summary", {})
    df = pd.DataFrame([{"outcome":k,"count":v} for k,v in data.get("call_outcomes",{}).items()])
    if not df.empty: st.plotly_chart(px.bar(df,x="outcome",y="count",title="Call outcomes"), use_container_width=True)
    st.json(data)
