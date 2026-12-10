import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import datetime

from resume_parser import extract_resume_text
from ai_analyzer import analyze_resume, check_ats_score
from report_generator import generate_report


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SkillSync AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# SESSION STATE
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "result" not in st.session_state:
    st.session_state.result = None

if "ats_result" not in st.session_state:
    st.session_state.ats_result = None

if "resume_filename" not in st.session_state:
    st.session_state.resume_filename = ""

if "ats_filename" not in st.session_state:
    st.session_state.ats_filename = ""


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def safe_number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def safe_list(value):
    return value if isinstance(value, list) else []


def safe_dict(value):
    return value if isinstance(value, dict) else {}


def clean_list(items):
    return [
        str(item).strip()
        for item in safe_list(items)
        if str(item).strip()
    ]


def display_list(items):
    items = safe_list(items)

    if items:
        for item in items:
            st.write(f"• {item}")
    else:
        st.info("No information available.")


def save_history(analysis_type, filename, result):
    st.session_state.history.append({
        "type": analysis_type,
        "filename": filename,
        "result": result,
        "date": datetime.now().strftime("%d-%m-%Y %H:%M")
    })


def show_metric(label, value, help_text=None):
    st.metric(
        label=label,
        value=value,
        help=help_text
    )


def show_pdf_download(result, filename):
    try:
        pdf = generate_report(result)

        st.download_button(
            label="📥 Download PDF Report",
            data=pdf,
            file_name=filename,
            mime="application/pdf",
            use_container_width=True
        )
    except Exception as e:
        st.error(f"PDF generation failed: {e}")


def show_doughnut(title, score, center_label="Score"):
    score = max(0, min(100, safe_number(score)))

    fig = go.Figure(
        data=[
            go.Pie(
                labels=[center_label, "Remaining"],
                values=[score, 100 - score],
                hole=0.68,
                textinfo="label+percent"
            )
        ]
    )

    fig.update_layout(
        title=title,
        height=330,
        showlegend=True,
        annotations=[
            dict(
                text=f"{score:.1f}%",
                x=0.5,
                y=0.5,
                font_size=24,
                showarrow=False
            )
        ]
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# ATS FREQUENCY LINE GRAPH
# =====================================================

def show_ats_frequency_line(df):

    st.subheader("📈 ATS Score Frequency Distribution")

    if df.empty:
        st.info("No ATS score data available.")
        return

    scores = pd.to_numeric(
        df["ATS Score"],
        errors="coerce"
    ).dropna()

    scores = scores.clip(0, 100)

    if scores.empty:
        st.info("No valid ATS scores available.")
        return

    # Create score ranges

    bins = list(range(0, 101, 10))

    labels = [
        "0-10",
        "10-20",
        "20-30",
        "30-40",
        "40-50",
        "50-60",
        "60-70",
        "70-80",
        "80-90",
        "90-100"
    ]

    frequency = pd.cut(
        scores,
        bins=bins,
        labels=labels,
        include_lowest=True,
        right=True
    )

    frequency_counts = (
        frequency.value_counts(sort=False)
        .reset_index()
    )

    frequency_counts.columns = [
        "ATS Score Range",
        "Frequency"
    ]

    # Line graph

    fig = px.line(
        frequency_counts,
        x="ATS Score Range",
        y="Frequency",
        markers=True,
        text="Frequency",
        title="Number of Resumes Across ATS Score Ranges"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=10),
        textposition="top center"
    )

    fig.update_layout(
        xaxis_title="ATS Score Range (%)",
        yaxis_title="Number of Analyses",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Each point represents the number of resume analyses "
        "whose ATS score falls within that range."
    )


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.title("🚀 SkillSync AI")

    st.caption("Your AI-powered career assistant")

    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "🏠 Dashboard",
            "📄 Resume Analyzer",
            "🎯 ATS Resume Checker",
            "📚 Analysis History"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.info(
        "Upload your resume, analyze your skills "
        "and discover career opportunities."
    )

    st.caption("Powered by Groq LLM")


# =====================================================
# DASHBOARD
# =====================================================

if page == "🏠 Dashboard":

    st.title("👋 Welcome to SkillSync AI")

    st.write(
        "Your intelligent workspace for resume analysis, "
        "ATS optimization and career growth."
    )

    st.divider()

    history = st.session_state.history

    if not history:

        st.info(
            "Your dashboard is waiting for its first analysis. "
            "Go to Resume Analyzer or ATS Resume Checker to begin."
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📄 Resume Analyzer")
            st.write(
                "Compare your resume with a job description "
                "and identify matching and missing skills."
            )

        with col2:
            st.subheader("🎯 ATS Checker")
            st.write(
                "Evaluate resume structure, keywords "
                "and ATS compatibility."
            )

    else:

        rows = []

        for item in history:

            result = safe_dict(item.get("result", {}))

            rows.append({
                "Resume": item.get("filename", "Unknown"),
                "Analysis Type": item.get("type", "Unknown"),
                "ATS Score": safe_number(
                    result.get("ats_score", 0)
                ),
                "Job Match": safe_number(
                    result.get("match_score", 0)
                ),
                "Date": item.get("date", "")
            })

        df = pd.DataFrame(rows)

        st.subheader("📊 Performance Overview")

        # FILTERS

        col1, col2 = st.columns(2)

        with col1:
            selected_type = st.selectbox(
                "Analysis Type",
                ["All"] + list(df["Analysis Type"].unique())
            )

        with col2:
            selected_resume = st.selectbox(
                "Resume",
                ["All"] + list(df["Resume"].unique())
            )

        filtered = df.copy()

        if selected_type != "All":
            filtered = filtered[
                filtered["Analysis Type"] == selected_type
            ]

        if selected_resume != "All":
            filtered = filtered[
                filtered["Resume"] == selected_resume
            ]

        # METRICS

        total = len(filtered)

        avg_ats = (
            filtered["ATS Score"].mean()
            if total else 0
        )

        avg_match = (
            filtered["Job Match"].mean()
            if total else 0
        )

        resume_count = filtered["Resume"].nunique()

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            show_metric("Total Analyses", total)

        with c2:
            show_metric("Average ATS Score", f"{avg_ats:.1f}%")

        with c3:
            show_metric("Average Job Match", f"{avg_match:.1f}%")

        with c4:
            show_metric("Resumes Analyzed", resume_count)

        st.divider()

        # SCORE COMPARISON

        st.subheader("📈 Resume Performance")

        score_df = filtered.melt(
            id_vars=["Resume"],
            value_vars=["ATS Score", "Job Match"],
            var_name="Score Type",
            value_name="Score"
        )

        if not score_df.empty:

            fig = px.bar(
                score_df,
                x="Resume",
                y="Score",
                color="Score Type",
                barmode="group",
                title="ATS Score vs Job Match",
                text_auto=".1f"
            )

            fig.update_layout(yaxis_range=[0, 100])

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # PIE AND DOUGHNUT

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("📊 Analysis Distribution")

            type_counts = filtered["Analysis Type"].value_counts()

            if not type_counts.empty:

                fig = px.pie(
                    names=type_counts.index,
                    values=type_counts.values,
                    title="Analysis Types"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        with col2:

            st.subheader("🎯 Average ATS Performance")

            show_doughnut(
                "ATS Score Distribution",
                avg_ats,
                "ATS Score"
            )

        # HISTOGRAM

        st.subheader("📉 ATS Score Histogram")

        fig = px.histogram(
            filtered,
            x="ATS Score",
            nbins=10,
            title="ATS Score Frequency"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # NEW LINE GRAPH

        show_ats_frequency_line(filtered)

        # ATS SCORE PROGRESSION LINE GRAPH

        st.subheader("📈 ATS Score Across Analyses")

        ats_progress = filtered.reset_index(drop=True).copy()
        ats_progress["Analysis Number"] = range(
            1,
            len(ats_progress) + 1
        )

        fig = px.line(
            ats_progress,
            x="Analysis Number",
            y="ATS Score",
            markers=True,
            title="ATS Score Progression"
        )

        fig.update_layout(
            xaxis_title="Analysis Number",
            yaxis_title="ATS Score (%)",
            yaxis_range=[0, 100]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # SKILL ANALYTICS

        matching = []
        missing = []

        for item in history:

            result = safe_dict(item.get("result", {}))

            matching.extend(
                clean_list(result.get("matching_skills", []))
            )

            missing.extend(
                clean_list(result.get("missing_skills", []))
            )

        st.divider()

        st.subheader("🧠 Skill Insights")

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Top Matching Skills**")

            if matching:

                counts = pd.Series(matching).value_counts().head(10)

                chart_df = counts.reset_index()
                chart_df.columns = ["Skill", "Count"]

                fig = px.bar(
                    chart_df,
                    x="Count",
                    y="Skill",
                    orientation="h",
                    title="Frequently Matching Skills"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No matching skills available.")

        with col2:

            st.markdown("**Frequently Missing Skills**")

            if missing:

                counts = pd.Series(missing).value_counts().head(10)

                chart_df = counts.reset_index()
                chart_df.columns = ["Skill", "Count"]

                fig = px.bar(
                    chart_df,
                    x="Count",
                    y="Skill",
                    orientation="h",
                    title="Frequently Missing Skills"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No missing skills available.")

        # RECORDS

        st.divider()

        st.subheader("📋 Recent Analysis Records")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered.to_csv(index=False).encode("utf-8")

        st.download_button(
            "📥 Export Dashboard Data",
            csv,
            "skillsync_dashboard.csv",
            "text/csv"
        )


# =====================================================
# RESUME ANALYZER
# =====================================================

elif page == "📄 Resume Analyzer":

    st.title("📄 AI Resume Analyzer")

    st.caption(
        "Understand your resume's relevance to a job description."
    )

    st.divider()

    with st.container(border=True):

        st.subheader("📤 Upload Your Resume")

        uploaded_file = st.file_uploader(
            "Choose PDF or DOCX",
            type=["pdf", "docx"],
            key="analyzer_upload"
        )

        job_description = st.text_area(
            "💼 Paste Job Description",
            height=180,
            placeholder="Paste the complete job description here..."
        )

        analyze_button = st.button(
            "🚀 Analyze My Resume",
            type="primary",
            use_container_width=True
        )

    if analyze_button:

        if uploaded_file is None:
            st.warning("Please upload a resume.")

        elif not job_description.strip():
            st.warning("Please enter a job description.")

        else:

            with st.spinner("🤖 AI is analyzing your resume..."):

                try:

                    resume_text = extract_resume_text(uploaded_file)

                    if not resume_text.strip():

                        st.error(
                            "Could not extract text. "
                            "Please upload a text-based PDF or DOCX."
                        )

                    else:

                        result = analyze_resume(
                            resume_text,
                            job_description
                        )

                        if not isinstance(result, dict):
                            raise ValueError(
                                "Invalid response from AI analyzer."
                            )

                        st.session_state.result = result
                        st.session_state.resume_filename = uploaded_file.name

                        save_history(
                            "Job Analysis",
                            uploaded_file.name,
                            result
                        )

                        st.success("Resume analysis completed!")

                except Exception as e:
                    st.error(f"Analysis failed: {e}")

    result = st.session_state.result

    if result:

        st.divider()

        st.header("📊 Analysis Results")

        match_score = max(
            0,
            min(100, safe_number(result.get("match_score", 0)))
        )

        ats_score = max(
            0,
            min(100, safe_number(result.get("ats_score", 0)))
        )

        overview, skills, careers, improvements = st.tabs([
            "📊 Overview",
            "🧠 Skills",
            "💼 Career Recommendations",
            "💡 Improvements"
        ])

        with overview:

            c1, c2 = st.columns(2)

            with c1:
                show_metric("Job Match Score", f"{match_score:.1f}%")

            with c2:
                show_metric("ATS Score", f"{ats_score:.1f}%")

            st.progress(int(match_score))

            col1, col2 = st.columns(2)

            with col1:
                show_doughnut("Job Match", match_score, "Matched")

            with col2:
                show_doughnut("ATS Compatibility", ats_score, "ATS Score")

            st.subheader("👤 Candidate Summary")

            st.write(
                result.get(
                    "candidate_summary",
                    "No summary available."
                )
            )

            st.subheader("📋 ATS Feedback")

            st.info(
                result.get(
                    "ats_feedback",
                    "No ATS feedback available."
                )
            )

        with skills:

            matching = clean_list(
                result.get("matching_skills", [])
            )

            missing = clean_list(
                result.get("missing_skills", [])
            )

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("✅ Matching Skills")
                st.metric("Total Matching", len(matching))
                display_list(matching)

            with col2:
                st.subheader("⚠️ Missing Skills")
                st.metric("Total Missing", len(missing))
                display_list(missing)

            if matching or missing:

                col1, col2 = st.columns(2)

                with col1:

                    skill_df = pd.DataFrame({
                        "Category": ["Matching", "Missing"],
                        "Count": [len(matching), len(missing)]
                    })

                    fig = px.pie(
                        skill_df,
                        names="Category",
                        values="Count",
                        title="Skill Distribution"
                    )

                    st.plotly_chart(fig, use_container_width=True)

                with col2:

                    skill_df = pd.DataFrame({
                        "Skill": matching + missing,
                        "Category": (
                            ["Matching"] * len(matching)
                            + ["Missing"] * len(missing)
                        )
                    })

                    fig = px.bar(
                        skill_df,
                        x="Skill",
                        color="Category",
                        title="Matching vs Missing Skills"
                    )

                    fig.update_layout(xaxis_tickangle=-45)

                    st.plotly_chart(fig, use_container_width=True)

        with careers:

            st.subheader("🌟 Recommended Career Roles")

            display_list(
                result.get("recommended_roles", [])
            )

            st.divider()

            st.subheader("🎯 Recommended Job Profiles")

            jobs = safe_list(
                result.get("recommended_jobs", [])
            )

            job_rows = []

            for job in jobs:

                if isinstance(job, dict):

                    job_rows.append({
                        "Job Title": job.get("job_title", "Unknown"),
                        "Company": job.get("company", "Not specified"),
                        "Match Percentage": max(
                            0,
                            min(
                                100,
                                safe_number(
                                    job.get("match_percentage", 0)
                                )
                            )
                        ),
                        "Required Skills": ", ".join(
                            clean_list(
                                job.get("required_skills", [])
                            )
                        ),
                        "Reason": job.get("reason", "")
                    })

            if job_rows:

                jobs_df = pd.DataFrame(job_rows)

                st.dataframe(
                    jobs_df,
                    use_container_width=True,
                    hide_index=True
                )

                fig = px.bar(
                    jobs_df,
                    x="Job Title",
                    y="Match Percentage",
                    color="Job Title",
                    text_auto=".1f",
                    title="Career Match Scores"
                )

                fig.update_layout(yaxis_range=[0, 100])

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.info("No recommended job profiles available.")

            st.caption(
                "These are AI-generated career suggestions, "
                "not verified live job vacancies."
            )

            st.divider()

            st.subheader("📚 Learning Recommendations")

            display_list(
                result.get("learning_recommendations", [])
            )

        with improvements:

            st.subheader("💡 Resume Improvements")

            display_list(
                result.get("resume_improvements", [])
            )

        st.divider()

        show_pdf_download(
            result,
            "SkillSync_Resume_Analysis.pdf"
        )


# =====================================================
# ATS RESUME CHECKER
# =====================================================

elif page == "🎯 ATS Resume Checker":

    st.title("🎯 ATS Resume Checker")

    st.caption(
        "Check your resume's structure, keywords and ATS readiness."
    )

    st.divider()

    with st.container(border=True):

        st.subheader("📤 Upload Resume")

        uploaded_file = st.file_uploader(
            "Choose PDF or DOCX",
            type=["pdf", "docx"],
            key="ats_upload"
        )

        check_button = st.button(
            "🔍 Check ATS Compatibility",
            type="primary",
            use_container_width=True
        )

    if check_button:

        if uploaded_file is None:
            st.warning("Please upload a resume.")

        else:

            with st.spinner("🤖 Evaluating ATS compatibility..."):

                try:

                    resume_text = extract_resume_text(uploaded_file)

                    if not resume_text.strip():

                        st.error(
                            "Could not extract text from the resume."
                        )

                    else:

                        result = check_ats_score(resume_text)

                        if not isinstance(result, dict):
                            raise ValueError(
                                "Invalid response from ATS checker."
                            )

                        st.session_state.ats_result = result
                        st.session_state.ats_filename = uploaded_file.name

                        save_history(
                            "ATS Check",
                            uploaded_file.name,
                            result
                        )

                        st.success("ATS evaluation completed!")

                except Exception as e:
                    st.error(f"ATS checking failed: {e}")

    result = st.session_state.ats_result

    if result:

        st.divider()

        st.header("📊 ATS Evaluation")

        ats_score = max(
            0,
            min(100, safe_number(result.get("ats_score", 0)))
        )

        overview, breakdown, suggestions = st.tabs([
            "📊 Overview",
            "📈 Score Breakdown",
            "💡 Recommendations"
        ])

        with overview:

            c1, c2 = st.columns(2)

            with c1:
                show_metric("Overall ATS Score", f"{ats_score:.1f}%")
                st.progress(int(ats_score))

            with c2:
                show_doughnut(
                    "ATS Compatibility",
                    ats_score,
                    "ATS Score"
                )

            st.divider()

            strengths = clean_list(result.get("strengths", []))
            weaknesses = clean_list(result.get("weaknesses", []))

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("✅ Strengths")
                st.metric("Total Strengths", len(strengths))
                display_list(strengths)

            with col2:
                st.subheader("⚠️ Weaknesses")
                st.metric("Total Weaknesses", len(weaknesses))
                display_list(weaknesses)

            if strengths or weaknesses:

                strength_df = pd.DataFrame({
                    "Category": ["Strengths", "Weaknesses"],
                    "Count": [len(strengths), len(weaknesses)]
                })

                fig = px.pie(
                    strength_df,
                    names="Category",
                    values="Count",
                    title="Strengths vs Weaknesses"
                )

                st.plotly_chart(fig, use_container_width=True)

            st.subheader("📝 Overall Feedback")

            st.info(
                result.get(
                    "overall_feedback",
                    "No overall feedback available."
                )
            )

        with breakdown:

            st.subheader("📈 ATS Score Breakdown")

            breakdown_data = safe_dict(
                result.get("score_breakdown", {})
            )

            numeric_data = {}

            for key, value in breakdown_data.items():

                try:
                    numeric_data[str(key)] = float(value)
                except (ValueError, TypeError):
                    continue

            if numeric_data:

                breakdown_df = pd.DataFrame({
                    "Category": list(numeric_data.keys()),
                    "Score": list(numeric_data.values())
                })

                fig = px.bar(
                    breakdown_df,
                    x="Category",
                    y="Score",
                    color="Category",
                    text_auto=True,
                    title="ATS Category Performance"
                )

                st.plotly_chart(fig, use_container_width=True)

                fig = px.pie(
                    breakdown_df,
                    names="Category",
                    values="Score",
                    title="ATS Score Components"
                )

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.info("No numeric breakdown available.")

            st.divider()

            st.subheader("📌 Missing Resume Sections")

            missing_sections = clean_list(
                result.get("missing_sections", [])
            )

            display_list(missing_sections)

            if missing_sections:

                missing_df = pd.DataFrame({
                    "Section": missing_sections,
                    "Count": [1] * len(missing_sections)
                })

                fig = px.bar(
                    missing_df,
                    x="Section",
                    y="Count",
                    title="Missing Resume Sections"
                )

                st.plotly_chart(fig, use_container_width=True)

        with suggestions:

            st.subheader("🔑 Keyword Suggestions")

            keywords = clean_list(
                result.get("keyword_suggestions", [])
            )

            display_list(keywords)

            if keywords:

                keyword_df = pd.DataFrame({
                    "Keyword": keywords,
                    "Count": [1] * len(keywords)
                })

                fig = px.bar(
                    keyword_df,
                    x="Keyword",
                    y="Count",
                    title="Recommended Keywords"
                )

                fig.update_layout(xaxis_tickangle=-45)

                st.plotly_chart(fig, use_container_width=True)

            st.divider()

            st.subheader("💡 Improvement Suggestions")

            improvements = clean_list(
                result.get("improvement_suggestions", [])
            )

            display_list(improvements)

            if improvements:

                improvement_df = pd.DataFrame({
                    "Suggestion": improvements,
                    "Count": [1] * len(improvements)
                })

                fig = px.bar(
                    improvement_df,
                    x="Count",
                    y="Suggestion",
                    orientation="h",
                    title="Areas to Improve"
                )

                st.plotly_chart(fig, use_container_width=True)

        st.divider()

        show_pdf_download(
            result,
            "SkillSync_ATS_Report.pdf"
        )


# =====================================================
# ANALYSIS HISTORY
# =====================================================

elif page == "📚 Analysis History":

    st.title("📚 Analysis History")

    st.caption(
        "Review your previous resume and ATS evaluations."
    )

    st.divider()

    history = st.session_state.history

    if not history:

        st.info("No analysis records available yet.")

    else:

        st.metric(
            "Total Analysis Records",
            len(history)
        )

        for index, item in enumerate(
            reversed(history),
            start=1
        ):

            filename = item.get("filename", "Unknown Resume")
            analysis_type = item.get("type", "Job Analysis")
            date = item.get("date", "Unknown Date")

            result = safe_dict(item.get("result", {}))

            with st.expander(
                f"{index}. {filename} | {analysis_type} | {date}"
            ):

                c1, c2 = st.columns(2)

                with c1:

                    if "ats_score" in result:
                        show_metric(
                            "ATS Score",
                            f"{safe_number(result.get('ats_score')):.1f}%"
                        )

                with c2:

                    if "match_score" in result:
                        show_metric(
                            "Job Match",
                            f"{safe_number(result.get('match_score')):.1f}%"
                        )

                st.json(result)

                show_pdf_download(
                    result,
                    f"Analysis_Report_{index}.pdf"
                )

        st.divider()

        if st.button(
            "🗑️ Clear All History",
            type="secondary",
            use_container_width=True
        ):

            st.session_state.history = []
            st.session_state.result = None
            st.session_state.ats_result = None
            st.session_state.resume_filename = ""
            st.session_state.ats_filename = ""

            st.success("Analysis history cleared.")

            st.rerun()


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "🚀 SkillSync AI | AI-Powered Resume & Career Assistant"
)

st.caption(
    "ATS scores are estimates generated by AI and do not "
    "guarantee a particular employer's ATS result."
)
