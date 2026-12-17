
import streamlit as st
import pandas as pd

from llm_provider import get_claude_usage

from config import (
    CLAUDE_MAX_REQUESTS,
    ENABLE_CLAUDE_FALLBACK
)

from agent import (
    run_monitoring,
    get_statistics,
    get_vehicle_entries,
    generate_summary,
    ask_agent
)

from database import (
    initialize_database,
    get_all_frames,
    get_all_alerts,
    search_by_object,
    search_by_time
)


# Page configuration
st.set_page_config(
    page_title="AI Drone Security System",
    page_icon="🛡️",
    layout="wide"
)


# Custom styling
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }

    [data-testid="stMetric"] {
        background-color: #192334;
        padding: 18px;
        border: 1px solid #334155;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: #fafafa;
    }

    h1, h2, h3 {
        color: #38bdf8;
    }
</style>
""", unsafe_allow_html=True)


initialize_database()


# Session memory
if "summary" not in st.session_state:
    st.session_state.summary = ""

if "messages" not in st.session_state:
    st.session_state.messages = []

if "ai_requests" not in st.session_state:
    st.session_state.ai_requests = 0


# Dashboard header
st.title("🛡️ AI Drone Security System")

st.caption(
    "Intelligent Property Monitoring | "
    "Gemini AI | SQLite | Context-Aware Alerts"
)

st.info(
    "Demonstration system using simulated drone "
    "observations and telemetry."
)


# Sidebar
with st.sidebar:

    st.header("Mission Control")

    st.success("System initialized")

    st.write("**Monitoring mode:** Simulation")
    st.write("**Primary AI:** Google Gemini")
    st.write("**Backup AI:** Claude Haiku")

    if ENABLE_CLAUDE_FALLBACK:
        st.success("Claude fallback enabled")
    else:
        st.info("Claude fallback disabled")

    claude_used = get_claude_usage()

    st.write(
        f"Claude requests: "
        f"{claude_used}/{CLAUDE_MAX_REQUESTS}"
    )

    st.progress(
        min(
            claude_used / max(CLAUDE_MAX_REQUESTS, 1),
            1.0
        )
    )

    st.caption(
        f"Remaining paid attempts: "
        f"{max(CLAUDE_MAX_REQUESTS - claude_used, 0)}"
    )
    st.write("**Database:** SQLite")

    st.divider()

    start = st.button(
        "▶ Run Monitoring",
        use_container_width=True
    )

    st.caption(
        "Previously successful frame analyses "
        "are reused from the database."
    )

    st.divider()

    st.write(
        f"AI requests this session: "
        f"{st.session_state.ai_requests}/10"
    )

    st.caption(
        "Developed by Sachin Kumar"
    )


# Execute monitoring only on button click
if start:

    progress = st.progress(0)
    status = st.empty()

    try:

        for result in run_monitoring():

            frame = result["frame"]

            progress.progress(
                min(frame["frame_id"] / 34, 1.0)
            )

            status.write(
                f"Processing frame "
                f"{frame['frame_id']}/34 — "
                f"{frame['location']}"
            )

        status.success(
            "Monitoring completed successfully."
        )

        st.session_state.summary = ""
        st.session_state.messages = []

    except Exception as error:

        st.error(
            f"Monitoring interrupted: "
            f"{type(error).__name__}"
        )


# Retrieve dashboard data
stats = get_statistics()
frames = get_all_frames()
alerts = get_all_alerts()
entries = get_vehicle_entries()


# Key performance indicators
st.subheader("Monitoring Overview")

success_rate = (
    stats["successful_frames"]
    / stats["total_frames"] * 100
    if stats["total_frames"] else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Frames Processed",
    stats["total_frames"]
)

col2.metric(
    "Analysis Success",
    f"{success_rate:.1f}%"
)

col3.metric(
    "Vehicle Entries",
    stats["vehicle_entries"]
)

col4.metric(
    "Total Alerts",
    stats["total_alerts"]
)

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Object Observations",
    stats["object_observations"]
)

col6.metric(
    "Critical Alerts",
    stats["critical_alerts"]
)

col7.metric(
    "Failed Analyses",
    stats["failed_frames"]
)

col8.metric(
    "Last Battery Reading",
    f"{frames[-1]['battery']}%"
    if frames else "N/A"
)


st.divider()


# Dashboard tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "🚨 Security Alerts",
    "🚗 Vehicle History",
    "🔍 Frame Search",
    "🤖 AI Agent"
])


# TAB 1: Monitoring overview
with tab1:

    st.subheader("Mission Summary")

    if frames:

        if st.button("Generate AI Summary"):

            if st.session_state.ai_requests >= 10:

                st.warning(
                    "Session AI request limit reached."
                )

            else:

                st.session_state.ai_requests += 1

                with st.spinner(
                    "Generating mission summary..."
                ):

                    st.session_state.summary = (
                        generate_summary()
                    )

        if st.session_state.summary:

            st.info(st.session_state.summary)

        st.subheader("Drone Battery Timeline")

        battery_df = pd.DataFrame(frames)

        battery_df["timestamp"] = pd.to_datetime(
            battery_df["timestamp"]
        )

        st.line_chart(
            battery_df.set_index("timestamp")[
                "battery"
            ]
        )

        st.subheader("Observations by Location")

        location_counts = (
            battery_df["location"].value_counts()
        )

        st.bar_chart(location_counts)

        st.subheader("Recent Observations")

        st.dataframe(
            battery_df[[
                "frame_id",
                "timestamp",
                "location",
                "description",
                "analysis_status"
            ]].tail(10),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Run monitoring to view mission data.")


# TAB 2: Security alerts
with tab2:

    st.subheader("Security Alert Center")

    severity = st.selectbox(
        "Filter by severity",
        ["All", "Critical", "High", "Medium", "Warning"]
    )

    filtered_alerts = [
        alert for alert in alerts
        if severity == "All"
        or alert["severity"] == severity
    ]

    if filtered_alerts:

        for alert in filtered_alerts:

            with st.container(border=True):

                heading = (
                    f"{alert['severity']} | "
                    f"{alert['alert_type']}"
                )

                if alert["severity"] == "Critical":

                    st.error(heading)

                elif alert["severity"] == "High":

                    st.warning(heading)

                else:

                    st.info(heading)

                st.write(alert["message"])

                st.write(
                    "**Recommendation:**",
                    alert["recommendation"]
                )

                st.caption(
                    f"Frame: {alert['frame_id']} | "
                    f"Time: {alert['timestamp']} | "
                    f"Location: {alert['location']}"
                )

    else:

        st.info("No matching alerts.")

    if alerts:

        st.download_button(
            "Download Alert Report",
            pd.DataFrame(alerts).to_csv(index=False),
            file_name="security_alerts.csv",
            mime="text/csv"
        )


# TAB 3: Vehicle history
with tab3:

    st.subheader("Vehicle Entry Tracking")

    st.caption(
        "Repeated observations are distinguished "
        "from separate vehicle entry events."
    )

    if entries:

        vehicle_df = pd.DataFrame(entries)

        st.dataframe(
            vehicle_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Vehicle Entry Distribution")

        st.bar_chart(
            vehicle_df["subtype"].value_counts()
        )

        st.download_button(
            "Download Vehicle History",
            vehicle_df.to_csv(index=False),
            file_name="vehicle_history.csv",
            mime="text/csv"
        )

    else:

        st.info("No vehicle entries recorded.")


# TAB 4: Frame searching
with tab4:

    st.subheader("Search Indexed Observations")

    search_mode = st.radio(
        "Search by",
        ["Object", "Time Range", "All Frames"],
        horizontal=True
    )

    if search_mode == "Object":

        keyword = st.text_input(
            "Enter object name, type or color",
            placeholder="truck, blue, Ford F150..."
        )

        if keyword.strip():

            results = search_by_object(
                keyword.strip()
            )

            st.write(
                f"Matching observations: {len(results)}"
            )

            st.dataframe(
                pd.DataFrame(results),
                use_container_width=True,
                hide_index=True
            )

    elif search_mode == "Time Range":

        start_time = st.text_input(
            "Start timestamp",
            value="2026-12-16T09:00:00"
        )

        end_time = st.text_input(
            "End timestamp",
            value="2026-12-17T01:01:00"
        )

        if st.button("Search Time Range"):

            from datetime import datetime

            try:

                start_dt = datetime.fromisoformat(
                    start_time
                )

                end_dt = datetime.fromisoformat(
                    end_time
                )

                if start_dt > end_dt:

                    st.error(
                        "Start time must be before end time."
                    )

                else:

                    results = search_by_time(
                        start_dt.isoformat(),
                        end_dt.isoformat()
                    )

                    st.write(
                        f"Matching frames: {len(results)}"
                    )

                    st.dataframe(
                        pd.DataFrame(results),
                        use_container_width=True,
                        hide_index=True
                    )

            except (ValueError, TypeError):

                st.error(
                    "Please enter valid ISO timestamps."
                )

    else:

        st.dataframe(
            pd.DataFrame(frames),
            use_container_width=True,
            hide_index=True
        )


# TAB 5: AI security assistant
with tab5:

    st.subheader("AI Security Assistant")

    st.caption(
        "Ask questions grounded in stored "
        "monitoring records."
    )

    st.markdown("""
    **Example questions:**

    - How many times did the blue truck enter?
    - What happened after midnight?
    - Were there any critical alerts?
    - Where was smoke detected?
    """)

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.write(message["content"])

    question = st.chat_input(
        "Ask about the monitoring session...",
        max_chars=500
    )

    if question:

        if st.session_state.ai_requests >= 10:

            st.warning(
                "Session AI request limit reached."
            )

        else:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):

                st.write(question)

            st.session_state.ai_requests += 1

            with st.chat_message("assistant"):

                with st.spinner("Analysing records..."):

                    answer = ask_agent(question)

                st.write(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })


st.divider()

st.caption(
    "AI Drone Security System | "
    "Simulated Monitoring Prototype | "
    "Developed by Sachin Kumar"
)
