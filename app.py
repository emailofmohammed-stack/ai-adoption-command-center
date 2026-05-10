import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# AI Adoption Command Center
# Synthetic demo only. No real company, employee, university, or user data.

st.set_page_config(
    page_title="AI Adoption Command Center",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {font-size: 2.2rem; font-weight: 750; margin-bottom: 0.2rem;}
    .sub-header {font-size: 1.05rem; color: #555; margin-bottom: 1.5rem;}
    .insight-box {background: #f7f7f8; padding: 1rem; border-left: 4px solid #333; border-radius: 0.6rem; margin-top: 0.8rem;}
    .risk-box {background: #fff8f0; padding: 1rem; border-left: 4px solid #bf6b00; border-radius: 0.6rem; margin-top: 0.8rem;}
    .action-box {background: #f2f8f4; padding: 1rem; border-left: 4px solid #2d7a46; border-radius: 0.6rem; margin-top: 0.8rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def generate_data():
    np.random.seed(42)
    departments = [
        "Finance", "Human Resources", "Marketing", "IT", "Operations",
        "Research", "Legal", "Executive Office", "Customer Support", "Facilities"
    ]

    dept_profile = pd.DataFrame({
        "department": departments,
        "licenses_assigned": [95, 82, 74, 110, 88, 92, 55, 40, 120, 45],
        "champion_strength": [2, 3, 5, 5, 1, 3, 2, 2, 4, 1],
        "privacy_concern_level": [5, 3, 2, 2, 2, 3, 5, 3, 2, 1],
        "workflow_fit": [3, 3, 5, 4, 2, 4, 2, 3, 5, 2],
        "manager_reinforcement": [2, 3, 5, 4, 1, 3, 2, 2, 4, 1]
    })

    weeks = list(range(1, 13))
    usage_rows = []
    for _, row in dept_profile.iterrows():
        dept = row["department"]
        licenses = row["licenses_assigned"]
        champion = row["champion_strength"]
        privacy = row["privacy_concern_level"]
        workflow_fit = row["workflow_fit"]
        manager = row["manager_reinforcement"]
        base_rate = 0.12 + (champion * 0.05) + (workflow_fit * 0.045) + (manager * 0.035) - (privacy * 0.035)

        for week in weeks:
            launch_bump = 0.12 if week <= 2 else 0
            growth = (week - 1) * (0.012 if champion >= 4 else -0.003)
            noise = np.random.normal(0, 0.025)
            active_rate = np.clip(base_rate + launch_bump + growth + noise, 0.04, 0.92)
            active_users = int(round(licenses * active_rate))
            actions_per_active_user = np.clip(np.random.normal(8 + champion * 2 + workflow_fit, 3), 2, 30)
            total_actions = int(active_users * actions_per_active_user)
            usage_rows.append({
                "week": week,
                "department": dept,
                "licenses_assigned": licenses,
                "active_users": active_users,
                "adoption_rate": round(active_users / licenses, 3),
                "copilot_actions": total_actions
            })
    weekly_usage = pd.DataFrame(usage_rows)

    latest = weekly_usage[weekly_usage["week"] == 12].copy().reset_index(drop=True)
    week6 = weekly_usage[weekly_usage["week"] == 6][["department", "adoption_rate"]].rename(columns={"adoption_rate": "week_6_retention"})
    latest = latest.merge(week6, on="department", how="left")
    latest["week_12_retention"] = latest["adoption_rate"]
    latest["non_users"] = latest["licenses_assigned"] - latest["active_users"]
    latest = latest.merge(dept_profile[["department", "champion_strength", "workflow_fit", "manager_reinforcement", "privacy_concern_level"]], on="department", how="left")
    latest["power_users"] = (latest["active_users"] * (0.18 + latest["champion_strength"] * 0.035)).astype(int)
    latest["habitual_users"] = (latest["active_users"] * (0.38 + latest["workflow_fit"] * 0.02)).astype(int)
    latest["novice_users"] = latest["active_users"] - latest["power_users"] - latest["habitual_users"]
    latest["novice_users"] = latest["novice_users"].clip(lower=0)
    latest["not_yet_active"] = latest["licenses_assigned"] - latest["active_users"]

    training_rows = []
    topics = ["Getting Started with AI at Work", "Microsoft 365 Copilot in Daily Workflows", "Responsible AI and Data Boundaries", "Prompting for Knowledge Work", "AI Workflow Coaching"]
    for _, prof in dept_profile.iterrows():
        registrations = int(np.random.randint(20, 95))
        attendance_rate = np.clip(0.55 + prof["manager_reinforcement"] * 0.07 + np.random.normal(0, 0.06), 0.35, 0.95)
        attendance = int(registrations * attendance_rate)
        confidence_after = np.clip(2.2 + prof["champion_strength"] * 0.45 + prof["workflow_fit"] * 0.25 - prof["privacy_concern_level"] * 0.15 + np.random.normal(0, 0.25), 1, 5)
        usage_lift = np.clip((prof["workflow_fit"] * 4) + (prof["champion_strength"] * 3) - (prof["privacy_concern_level"] * 2) + np.random.normal(0, 3), -8, 35)
        training_rows.append({
            "department": prof["department"],
            "training_topic": np.random.choice(topics),
            "registrations": registrations,
            "attendance": attendance,
            "attendance_rate": round(attendance / registrations, 3),
            "confidence_after_training": round(confidence_after, 1),
            "usage_lift_2_weeks_pct": round(usage_lift, 1)
        })
    training = pd.DataFrame(training_rows)

    friction_themes = [
        "Access / licensing confusion", "Privacy and data questions", "Bad output / accuracy concern", "Prompt help",
        "Workflow fit question", "Which tool should I use?", "Permissions / SharePoint access", "Manager guidance gap"
    ]
    friction_rows = []
    for _, prof in dept_profile.iterrows():
        for theme in friction_themes:
            base = 4
            if "Privacy" in theme: base += prof["privacy_concern_level"] * 4
            if "Bad output" in theme and prof["department"] == "Research": base += 14
            if "Prompt help" in theme: base += max(0, 20 - prof["champion_strength"] * 3)
            if "Workflow fit" in theme: base += max(0, 18 - prof["workflow_fit"] * 3)
            if "Manager" in theme: base += max(0, 16 - prof["manager_reinforcement"] * 3)
            if "Access" in theme and prof["department"] in ["Finance", "Legal", "Facilities"]: base += 8
            count = max(0, int(np.random.normal(base, 3)))
            friction_rows.append({"department": prof["department"], "theme": theme, "count": count, "severity": np.random.choice(["Low", "Medium", "High"], p=[0.45, 0.4, 0.15])})
    friction = pd.DataFrame(friction_rows)

    responsible_rows = []
    for _, prof in dept_profile.iterrows():
        responsible_rows.append({
            "department": prof["department"],
            "privacy_questions": int(prof["privacy_concern_level"] * np.random.randint(4, 9)),
            "sensitive_data_uncertainty": int(prof["privacy_concern_level"] * np.random.randint(2, 7)),
            "human_review_confidence": round(np.clip(5.2 - prof["privacy_concern_level"] * 0.35 + prof["workflow_fit"] * 0.15 + np.random.normal(0, 0.25), 1, 5), 1),
            "policy_guidance_requests": int(prof["privacy_concern_level"] * np.random.randint(2, 6)),
            "verification_habit_score": round(np.clip(2.1 + prof["manager_reinforcement"] * 0.3 + prof["champion_strength"] * 0.2 + np.random.normal(0, 0.25), 1, 5), 1)
        })
    responsible = pd.DataFrame(responsible_rows)

    workflows = {
        "Finance": "Monthly variance summary", "Human Resources": "Policy FAQ drafting", "Marketing": "Campaign copy review", "IT": "Knowledge article drafting",
        "Operations": "Shift handoff summary", "Research": "Transcript and literature summary", "Legal": "Policy comparison draft", "Executive Office": "Briefing preparation",
        "Customer Support": "Ticket response drafting", "Facilities": "Maintenance communication summary"
    }
    workflow_rows = []
    for _, prof in dept_profile.iterrows():
        dept = prof["department"]
        adoption = latest[latest["department"] == dept]["adoption_rate"].iloc[0]
        workflows_improved = max(0, int((prof["workflow_fit"] + prof["champion_strength"]) * adoption * 3))
        hours_saved = round(workflows_improved * np.random.uniform(6, 22), 1)
        miss_score = round(np.clip(1.5 + adoption * 3 + prof["workflow_fit"] * 0.25 + np.random.normal(0, 0.3), 1, 5), 1)
        workflow_rows.append({
            "department": dept, "example_workflow": workflows[dept], "workflows_improved": workflows_improved,
            "estimated_hours_saved_monthly": hours_saved, "would_they_miss_it_score": miss_score,
            "workflow_confidence": round(np.clip(1.8 + prof["workflow_fit"] * 0.45 + prof["champion_strength"] * 0.22 + np.random.normal(0, 0.25), 1, 5), 1)
        })
    workflow_value = pd.DataFrame(workflow_rows)

    intervention_rows = []
    for _, prof in dept_profile.iterrows():
        dept = prof["department"]
        row = latest[latest["department"] == dept].iloc[0]
        train = training[training["department"] == dept].iloc[0]
        resp = responsible[responsible["department"] == dept].iloc[0]
        if row["adoption_rate"] < 0.25 and prof["privacy_concern_level"] >= 4:
            diagnosis = "Access exists, but trust and data concerns are blocking usage."
            intervention = "Run responsible-use workshop with safe workflow examples."
            priority = "High"
        elif train["attendance_rate"] > 0.7 and row["week_12_retention"] < 0.35:
            diagnosis = "Training attendance is not turning into sustained use."
            intervention = "Schedule small-group workflow coaching after training."
            priority = "High"
        elif prof["champion_strength"] <= 2 and row["adoption_rate"] < 0.3:
            diagnosis = "Low adoption and weak peer support."
            intervention = "Identify local champion and run targeted demo."
            priority = "Medium"
        elif resp["verification_habit_score"] < 3:
            diagnosis = "Users may need stronger review and verification habits."
            intervention = "Offer AI output review and verification session."
            priority = "Medium"
        elif row["power_users"] > 15 and row["adoption_rate"] > 0.45:
            diagnosis = "Strong usage exists; capture what is working."
            intervention = "Document playbooks from power users and share examples."
            priority = "Medium"
        else:
            diagnosis = "Adoption is stable but could be reinforced."
            intervention = "Use office hours and manager talking points to sustain adoption."
            priority = "Low"
        intervention_rows.append({"department": dept, "pattern_detected": diagnosis, "recommended_intervention": intervention, "priority": priority, "status": np.random.choice(["Not started", "Planned", "In progress"], p=[0.45, 0.35, 0.20]), "follow_up_window": np.random.choice(["2 weeks", "30 days", "6 weeks"])})
    interventions = pd.DataFrame(intervention_rows)

    return weekly_usage, latest, training, friction, responsible, workflow_value, interventions

weekly_usage, latest, training, friction, responsible, workflow_value, interventions = generate_data()

st.markdown('<div class="main-header">AI Adoption Command Center</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">A synthetic dashboard for moving from AI access to real adoption — without turning adoption analytics into surveillance.</div>', unsafe_allow_html=True)
st.info("Synthetic demo only. No real employee, university, company, prompt, or private data is used. The goal is to show how an enablement team could track support needs responsibly.")

selected_dept = st.sidebar.selectbox("Department", ["All"] + sorted(latest["department"].unique().tolist()))
selected_week = st.sidebar.slider("Week", 1, 12, 12)

def filter_dept(df):
    if selected_dept == "All":
        return df
    return df[df["department"] == selected_dept] if "department" in df.columns else df

usage_filtered = weekly_usage[weekly_usage["week"] <= selected_week]
usage_latest_filtered = latest.copy()
if selected_dept != "All":
    usage_latest_filtered = usage_latest_filtered[usage_latest_filtered["department"] == selected_dept]
    usage_filtered = usage_filtered[usage_filtered["department"] == selected_dept]

def pct(x): return f"{x*100:.1f}%"

tabs = st.tabs(["Executive Snapshot", "Adoption Segments", "Training Impact", "Support Friction", "Responsible AI Signals", "Workflow Value", "Intervention Queue"])

with tabs[0]:
    st.subheader("Executive Snapshot")
    total_licenses = int(usage_latest_filtered["licenses_assigned"].sum())
    total_active = int(usage_latest_filtered["active_users"].sum())
    adoption_rate = total_active / total_licenses if total_licenses else 0
    avg_week12 = usage_latest_filtered["week_12_retention"].mean()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Licenses assigned", f"{total_licenses:,}")
    c2.metric("Active users", f"{total_active:,}")
    c3.metric("Current adoption rate", pct(adoption_rate))
    c4.metric("Week 12 retention", pct(avg_week12))
    weekly_summary = usage_filtered.groupby("week", as_index=False).agg({"licenses_assigned":"sum","active_users":"sum","copilot_actions":"sum"})
    weekly_summary["adoption_rate"] = weekly_summary["active_users"] / weekly_summary["licenses_assigned"]
    fig = px.line(weekly_summary, x="week", y="adoption_rate", markers=True, title="Adoption rate over time")
    fig.update_layout(yaxis_tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)
    top_friction = filter_dept(friction).groupby("theme", as_index=False)["count"].sum().sort_values("count", ascending=False).head(5)
    fig2 = px.bar(top_friction, x="count", y="theme", orientation="h", title="Top support friction themes")
    st.plotly_chart(fig2, use_container_width=True)
    st.markdown('<div class="insight-box"><b>What this means:</b> Adoption is not just license coverage. The useful signal is whether usage survives after the launch period and turns into repeat behavior.</div>', unsafe_allow_html=True)
    st.markdown('<div class="action-box"><b>Recommended action:</b> Use the intervention queue to connect low adoption patterns to specific support actions: workflow coaching, responsible-use guidance, office hours, or champion activation.</div>', unsafe_allow_html=True)

with tabs[1]:
    st.subheader("Adoption Segments")
    seg = usage_latest_filtered[["department","power_users","habitual_users","novice_users","not_yet_active"]].copy()
    seg_long = seg.melt(id_vars="department", var_name="segment", value_name="users")
    seg_long["segment"] = seg_long["segment"].replace({"power_users":"Power users", "habitual_users":"Building habit", "novice_users":"Trying it", "not_yet_active":"Not yet active"})
    fig = px.bar(seg_long, x="department", y="users", color="segment", title="AI adoption segments by department")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(seg, use_container_width=True)
    st.markdown('<div class="insight-box"><b>What this means:</b> A department with many “trying it” users may not need more access. It may need examples, coaching, or manager reinforcement.</div>', unsafe_allow_html=True)

with tabs[2]:
    st.subheader("Training Impact")
    tr = filter_dept(training)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registrations", f"{int(tr['registrations'].sum()):,}")
    c2.metric("Attendance", f"{int(tr['attendance'].sum()):,}")
    attendance_rate = tr["attendance"].sum() / tr["registrations"].sum() if tr["registrations"].sum() else 0
    c3.metric("Attendance rate", pct(attendance_rate))
    c4.metric("Avg. confidence", f"{tr['confidence_after_training'].mean():.1f}/5")
    fig = px.scatter(tr, x="attendance_rate", y="usage_lift_2_weeks_pct", size="attendance", color="department", hover_data=["training_topic", "confidence_after_training"], title="Training attendance vs. usage lift after training")
    fig.update_layout(xaxis_tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(tr.sort_values("usage_lift_2_weeks_pct", ascending=False), use_container_width=True)
    st.markdown('<div class="insight-box"><b>What this means:</b> Training attendance is useful, but the better signal is whether usage increases after training.</div>', unsafe_allow_html=True)

with tabs[3]:
    st.subheader("Support Friction")
    fr = filter_dept(friction)
    if selected_dept == "All":
        heat = fr.pivot_table(index="theme", columns="department", values="count", aggfunc="sum").fillna(0)
        fig = px.imshow(heat, text_auto=True, aspect="auto", title="Support friction heatmap")
    else:
        fig = px.bar(fr.sort_values("count", ascending=False), x="count", y="theme", orientation="h", title=f"Support friction themes — {selected_dept}")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(fr.sort_values("count", ascending=False), use_container_width=True)
    st.markdown('<div class="insight-box"><b>What this means:</b> Support questions are not just noise. They are early signals of adoption friction.</div>', unsafe_allow_html=True)

with tabs[4]:
    st.subheader("Responsible AI Signals")
    ra = filter_dept(responsible)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Privacy questions", int(ra["privacy_questions"].sum()))
    c2.metric("Sensitive-data uncertainty", int(ra["sensitive_data_uncertainty"].sum()))
    c3.metric("Human review confidence", f"{ra['human_review_confidence'].mean():.1f}/5")
    c4.metric("Verification habit score", f"{ra['verification_habit_score'].mean():.1f}/5")
    fig = px.bar(ra, x="department", y=["privacy_questions", "sensitive_data_uncertainty", "policy_guidance_requests"], title="Responsible AI guidance signals")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(ra, use_container_width=True)
    st.markdown('<div class="risk-box"><b>Responsible tracking principle:</b> This dashboard does not inspect prompt content or rank employees. It tracks aggregate support needs so teams can provide better guidance.</div>', unsafe_allow_html=True)

with tabs[5]:
    st.subheader("Workflow Value")
    wv = filter_dept(workflow_value)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Workflows improved", int(wv["workflows_improved"].sum()))
    c2.metric("Est. hours saved / month", f"{wv['estimated_hours_saved_monthly'].sum():.1f}")
    c3.metric("Would-they-miss-it score", f"{wv['would_they_miss_it_score'].mean():.1f}/5")
    c4.metric("Workflow confidence", f"{wv['workflow_confidence'].mean():.1f}/5")
    fig = px.scatter(wv, x="would_they_miss_it_score", y="estimated_hours_saved_monthly", size="workflows_improved", color="department", hover_data=["example_workflow", "workflow_confidence"], title="Workflow value: usefulness vs. estimated time saved")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(wv.sort_values("estimated_hours_saved_monthly", ascending=False), use_container_width=True)
    st.markdown('<div class="insight-box"><b>What this means:</b> Usage only matters if it connects to workflows people would actually miss if the tool disappeared.</div>', unsafe_allow_html=True)

with tabs[6]:
    st.subheader("Intervention Queue")
    iq = filter_dept(interventions).copy()
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    iq["priority_sort"] = iq["priority"].map(priority_order)
    iq = iq.sort_values(["priority_sort", "department"]).drop(columns=["priority_sort"])
    st.dataframe(iq, use_container_width=True)
    priority_counts = iq["priority"].value_counts().reset_index()
    priority_counts.columns = ["priority", "count"]
    fig = px.pie(priority_counts, values="count", names="priority", title="Intervention priority mix")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('<div class="action-box"><b>Why this matters:</b> The point of adoption analytics is not to shame low-usage groups. It is to choose the right support action next.</div>', unsafe_allow_html=True)

st.divider()
st.caption("Built as a portfolio prototype. Synthetic data only. Designed for responsible AI adoption measurement, not employee surveillance.")
