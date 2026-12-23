

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from modules.threat_detector import detect_threat
from modules.explainability import explain_message
from modules.url_analyzer import analyze_url
from modules.database import (
    initialize_database,
    save_investigation,
    get_all_investigations
)
from modules.report_generator import generate_report
from modules.ai_explainer import (
    generate_ai_explanation,
    generate_url_explanation
)

st.set_page_config(
    page_title="SentinelIQ | Threat Intelligence",
    page_icon="🛡️",
    layout="wide"
)

initialize_database()

st.markdown("""
<style>
.main {
    background-color: #0b1020;
}
[data-testid="stSidebar"] {
    background-color: #111827;
}
.stMetric {
    background-color: #182235;
    padding: 18px;
    border-radius: 12px;
}
div.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ SentinelIQ")
st.caption(
    "AI-Powered Digital Threat Intelligence & Risk Investigation System"
)
st.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Message Investigation",
        "URL Investigation",
        "Investigation History"
    ]
)


def show_metrics(records):
    total = len(records)
    high = sum(1 for item in records if item[4] == "High")
    medium = sum(1 for item in records if item[4] == "Medium")
    low = sum(1 for item in records if item[4] == "Low")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Investigations", total)
    col2.metric("High Risk", high)
    col3.metric("Medium Risk", medium)
    col4.metric("Low Risk", low)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("Security Overview")

    records = get_all_investigations()
    show_metrics(records)

    st.divider()

    if records:
        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Message", "Prediction", "Confidence",
                "Risk Level", "Risk Score", "Created At"
            ]
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Investigation Category Distribution")
            category_data = df["Prediction"].value_counts().reset_index()
            category_data.columns = ["Category", "Count"]

            fig = px.pie(
                category_data,
                names="Category",
                values="Count",
                hole=0.45
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Risk Level Distribution")
            risk_data = df["Risk Level"].value_counts().reset_index()
            risk_data.columns = ["Risk Level", "Count"]

            fig = px.bar(
                risk_data,
                x="Risk Level",
                y="Count",
                color="Risk Level"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Recent Investigations")
        st.dataframe(df.head(10), use_container_width=True)

    else:
        st.info("No investigations yet. Start by investigating a message or URL.")


# ---------------- MESSAGE INVESTIGATION ----------------

elif page == "Message Investigation":

    st.subheader("🔍 Message Threat Investigation")

    message = st.text_area(
        "Enter a message to investigate",
        placeholder="Your bank account is blocked. Verify your password immediately...",
        height=150
    )

    if st.button("Analyze Message", type="primary"):

        if not message.strip():
            st.warning("Please enter a message first.")

        else:
            try:
                with st.spinner("Analyzing message..."):
                    result = detect_threat(message)
                    explanations = explain_message(message)

                    prediction = result["prediction"]
                    confidence = result["confidence"]
                    risk_level = result["risk_level"]

                    risk_score = (
                        80 if risk_level == "High"
                        else 50 if risk_level == "Medium"
                        else 15
                    )

                    investigation = {
                        "message": message,
                        "prediction": prediction,
                        "confidence": confidence,
                        "risk_level": risk_level,
                        "risk_score": risk_score
                    }

                    investigation_id = save_investigation(
                        message,
                        prediction,
                        confidence,
                        risk_level,
                        risk_score
                    )

                    st.session_state["latest_investigation"] = investigation
                    st.session_state["message_explanations"] = explanations
                    st.session_state["message_investigation_id"] = investigation_id
                    st.session_state.pop("message_ai_explanation", None)

                st.success("Message investigation completed!")

            except Exception as error:
                st.error("We couldn't complete the investigation.")
                print("Message investigation error:", error)

    latest = st.session_state.get("latest_investigation")

    if latest:

        st.divider()
        st.subheader("Investigation Results")

        col1, col2, col3 = st.columns(3)
        col1.metric("Prediction", latest["prediction"].upper())
        col2.metric("Confidence", f'{latest["confidence"]}%')
        col3.metric("Risk Level", latest["risk_level"])

        st.progress(latest["risk_score"] / 100)
        st.write(f"**Prototype risk indicator:** {latest['risk_score']}/100")

        st.caption(
            "This is a category-based prototype indicator, "
            "not a calibrated probability of harm."
        )

        st.subheader("Explainability")

        explanations = st.session_state.get("message_explanations", [])

        if explanations:
            st.dataframe(
                pd.DataFrame(explanations),
                use_container_width=True
            )
        else:
            st.info("No recognizable TF-IDF terms were found.")

        st.caption(
            "Highlighted terms show TF-IDF importance, not proof "
            "that a particular word caused the prediction."
        )

        st.caption(
            f"Investigation ID: "
            f"{st.session_state.get('message_investigation_id', 'N/A')}"
        )

        st.divider()
        st.subheader("🤖 AI Message Explanation")

        if st.button("Generate AI Message Explanation"):

            with st.spinner("Generating AI message explanation..."):
                explanation = generate_ai_explanation(
                    latest["message"],
                    latest["prediction"],
                    latest["confidence"],
                    latest["risk_level"],
                    explanations
                )

                st.session_state["message_ai_explanation"] = explanation

        if "message_ai_explanation" in st.session_state:
            st.markdown(st.session_state["message_ai_explanation"])

        st.divider()
        st.subheader("📄 Investigation Report")

        if st.button("Generate PDF Investigation Report"):

            try:
                filepath = generate_report(latest)

                with open(filepath, "rb") as pdf_file:
                    st.download_button(
                        "Download PDF Report",
                        data=pdf_file,
                        file_name="SentinelIQ_Report.pdf",
                        mime="application/pdf"
                    )

            except Exception as error:
                st.error("Unable to generate the PDF report.")
                print("PDF report error:", error)

        st.warning(
            "This model is trained on a small synthetic dataset. "
            "Its predictions and confidence scores are experimental."
        )


# ---------------- URL INVESTIGATION ----------------

elif page == "URL Investigation":

    st.subheader("🌐 URL Risk Investigation")

    url = st.text_input(
        "Enter URL",
        placeholder="https://example.com"
    )

    if st.button("Analyze URL", type="primary"):

        if not url.strip():
            st.warning("Please enter a URL.")

        else:
            try:
                with st.spinner("Analyzing URL..."):
                    result = analyze_url(url)

                    investigation_id = save_investigation(
                        url,
                        "URL Analysis",
                        None,
                        result["risk_level"],
                        result["risk_score"]
                    )

                    st.session_state["latest_url_result"] = result
                    st.session_state["url_investigation_id"] = investigation_id
                    st.session_state.pop("url_ai_explanation", None)

                st.success("URL investigation completed successfully!")

            except Exception as error:
                st.error("Unable to complete URL investigation.")
                print("URL investigation error:", error)

    url_result = st.session_state.get("latest_url_result")

    if url_result:

        st.divider()
        st.subheader("URL Investigation Results")

        col1, col2 = st.columns(2)

        col1.metric(
            "Risk Score",
            f"{url_result['risk_score']}/100"
        )

        col2.metric(
            "Risk Level",
            url_result["risk_level"]
        )

        st.progress(url_result["risk_score"] / 100)

        st.subheader("Investigation Findings")

        for finding in url_result["findings"]:
            st.write("•", finding)

        st.caption(
            f"Investigation ID: "
            f"{st.session_state.get('url_investigation_id', 'N/A')}"
        )

        st.divider()
        st.subheader("🤖 AI URL Security Explanation")

        if st.button("Generate AI URL Explanation"):

            with st.spinner("Generating AI URL explanation..."):
                explanation = generate_url_explanation(
                    url_result["url"],
                    url_result["risk_score"],
                    url_result["risk_level"],
                    url_result["findings"]
                )

                st.session_state["url_ai_explanation"] = explanation

        if "url_ai_explanation" in st.session_state:
            st.markdown(st.session_state["url_ai_explanation"])

        st.warning(
            "This is a basic URL-pattern analysis. It does not check "
            "live website reputation, malware databases, or website content. "
            "The AI explanation uses the supplied findings and does not "
            "mean the website was visited or scanned. "
            "A low score does not guarantee safety."
        )


# ---------------- INVESTIGATION HISTORY ----------------

elif page == "Investigation History":

    st.subheader("📋 Investigation History")

    records = get_all_investigations()

    if records:
        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Message", "Prediction", "Confidence",
                "Risk Level", "Risk Score", "Created At"
            ]
        )

        st.dataframe(df, use_container_width=True)

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Investigation History (CSV)",
            data=csv_data,
            file_name="SentinelIQ_History.csv",
            mime="text/csv"
        )

    else:
        st.info("No investigation records available yet.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    f"SentinelIQ | AI-assisted preliminary threat analysis "
    f"| © {datetime.now().year}"
)
