
import streamlit as st
import requests
import pandas as pd
import time
from datetime import datetime

st.set_page_config(
    page_title="API Performance Monitor",
    page_icon="📊",
    layout="wide"
)

st.title("API Performance Monitor")
st.write("Monitor API availability and performance")

apis = {
    "Posts API": "https://jsonplaceholder.typicode.com/posts/1",
    "Users API": "https://jsonplaceholder.typicode.com/users/1",
    "Comments API": "https://jsonplaceholder.typicode.com/comments/1"
}

if "history" not in st.session_state:
    st.session_state.history = []

def check_api(name, url):

    try:
        start_time = time.time()
        response = requests.get(url, timeout=5)
        end_time = time.time()

        response_time = (end_time - start_time) * 1000

        return {
            "Time": datetime.now().strftime("%H:%M:%S"),
            "API Name": name,
            "Status Code": response.status_code,
            "Response Time (ms)": round(response_time, 2),
            "Status": "Working" if response.ok else "Error"
        }

    except requests.exceptions.RequestException:

        return {
            "Time": datetime.now().strftime("%H:%M:%S"),
            "API Name": name,
            "Status Code": None,
            "Response Time (ms)": None,
            "Status": "Connection Failed"
        }

if st.button("Check APIs"):

    for name, url in apis.items():
        result = check_api(name, url)
        st.session_state.history.append(result)

if st.session_state.history:

    df = pd.DataFrame(st.session_state.history)

    total = len(apis)
    latest = df.groupby("API Name", sort=False).tail(1)
    working = (latest["Status"] == "Working").sum()
    failed = total - working

    col1, col2, col3 = st.columns(3)

    col1.metric("Total APIs", total)
    col2.metric("Working APIs", working)
    col3.metric("Failed APIs", failed)

    st.subheader("Latest Monitoring Results")
    st.dataframe(latest, use_container_width=True)

    st.subheader("Monitoring History")
    st.dataframe(df, use_container_width=True)

    st.subheader("Response Time History")

    chart_data = df.dropna(
        subset=["Response Time (ms)"]
    )

    st.line_chart(
        chart_data,
        x="Time",
        y="Response Time (ms)",
        color="API Name"
    )

    st.download_button(
        "Download History CSV",
        df.to_csv(index=False),
        file_name="api_monitoring_history.csv"
    )

else:
    st.info("Click Check APIs to start monitoring.")
