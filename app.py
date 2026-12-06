
import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart

st.set_page_config(
    page_title="ACADEX",
    page_icon="🎓",
    layout="wide"
)

data = {
    "Student_ID": [101,102,103,104,105,106,107,108,109,110],
    "Name": ["Aarav","Simran","Rahul","Priya","Arjun",
             "Mehak","Kabir","Ananya","Rohan","Ishita"],
    "Maths": [85,45,65,92,38,75,55,88,42,95],
    "Science": [90,50,70,95,40,80,60,85,45,98],
    "English": [78,55,72,88,42,82,65,90,50,94],
    "Attendance": [95,65,80,98,55,85,70,96,60,99],
    "Assignment_Score": [90,48,68,94,35,78,58,92,40,97]
}

df = pd.DataFrame(data)

# DATA UPLOAD FEATURE
st.sidebar.divider()
st.sidebar.subheader("📂 Upload Student Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel file",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    try:
        if uploaded_file.name.endswith(".csv"):
            uploaded_df = pd.read_csv(uploaded_file)
        else:
            uploaded_df = pd.read_excel(uploaded_file)

        required_columns = [
            "Student_ID",
            "Name",
            "Maths",
            "Science",
            "English",
            "Attendance",
            "Assignment_Score"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in uploaded_df.columns
        ]

        if missing_columns:
            st.sidebar.error(
                f"Missing columns: {', '.join(missing_columns)}"
            )
            st.stop()

        df = uploaded_df[required_columns].copy()

        st.sidebar.success("Student data uploaded successfully!")

    except Exception as e:
        st.sidebar.error(f"Unable to read file: {e}")
        st.stop()

df["Average_Score"] = df[
    ["Maths","Science","English"]
].mean(axis=1)

def check_risk(row):
    if row["Average_Score"] < 50 or row["Attendance"] < 60:
        return "High Risk"
    elif row["Average_Score"] < 65 or row["Attendance"] < 75:
        return "Moderate Risk"
    return "Low Risk"

df["Risk_Level"] = df.apply(check_risk, axis=1)

def recommendation(row):
    weakest = row[["Maths","Science","English"]].idxmin()

    if row["Risk_Level"] == "High Risk":
        return f"Urgent support: Focus on {weakest} and attendance."
    elif row["Risk_Level"] == "Moderate Risk":
        return f"Practice {weakest} regularly."
    return f"Continue revision of {weakest}."

df["Recommendation"] = df.apply(recommendation, axis=1)

# SIDEBAR
st.sidebar.title("🎓 ACADEX")
st.sidebar.caption("Student Performance Support")

page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Student Analysis", "Recommendations"]
)

# HEADER
st.title("🎓 ACADEX")
st.caption("BEYOND MARKS. TOWARDS POTENTIAL.")
st.divider()

if page == "Overview":
        # CLASS-LEVEL PERFORMANCE INSIGHTS

    class_average = df["Average_Score"].mean()

    top_student = df.loc[df["Average_Score"].idxmax()]

    high_risk_count = (df["Risk_Level"] == "High Risk").sum()

    st.subheader("📊 Class Performance Insights")

    col1, col2, col3 = st.columns(3)

    col1.metric("Class Average", f"{class_average:.2f}%")

    col2.metric(
        "Top Performer",
        str(top_student["Name"]),
        f"{top_student['Average_Score']:.2f}%"
    )

    col3.metric("High Risk Students", int(high_risk_count))
       
    # CLASS SUBJECT-WISE COMPARISON

    st.subheader("📚 Class Subject Performance")

    subject_averages = df[["Maths", "Science", "English"]].mean().reset_index()

    subject_averages.columns = ["Subject", "Average Marks"]

    fig = px.bar(
        subject_averages,
        x="Subject",
        y="Average Marks",
        color="Subject",
        text="Average Marks",
        title="Average Performance Across All Subjects",
        color_discrete_map={
            "Maths": "#4776E6",
            "Science": "#18A999",
            "English": "#F4A261"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        marker_line_width=0
    )

    fig.update_layout(
        height=380,
        yaxis=dict(
            title="Average Marks (%)",
            range=[0, 110],
            dtick=20
        ),
        xaxis_title="Subjects",
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)


    st.header("📊 Academic Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("👨‍🎓 Total Students", len(df))

    c2.metric(
        "🟢 Low Risk Students",
        (df["Risk_Level"] == "Low Risk").sum()
    )

    c3.metric(
        "🟠 Moderate Risk Students",
        (df["Risk_Level"] == "Moderate Risk").sum()
    )

    st.divider()

    left,right = st.columns(2)

    with left:
        subject_avg = df[
            ["Maths","Science","English"]
        ].mean().reset_index()

        subject_avg.columns = ["Subject","Average Marks"]

        fig = px.bar(
            subject_avg,
            x="Subject",
            y="Average Marks",
            title="Subject-wise Performance",
            color="Subject",
            range_y=[0,100]
        )

        st.plotly_chart(fig,use_container_width=True)

    with right:
        risk = df["Risk_Level"].value_counts().reset_index()
        risk.columns = ["Risk Level","Students"]

        fig = px.pie(
            risk,
            names="Risk Level",
            values="Students",
            hole=0.45,
            title="Student Risk Distribution",
            color="Risk Level",
            color_discrete_map={
                "Low Risk":"green",
                "Moderate Risk":"orange",
                "High Risk":"red"
            }
        )

        st.plotly_chart(fig,use_container_width=True)

        st.subheader("🎓 Student Records")

    # SEARCH STUDENTS
    search_name = st.text_input("🔍 Search Student by Name")

    # FILTER BY RISK LEVEL
    risk_filter = st.selectbox(
        "Filter by Risk Level",
        ["All", "Low Risk", "Moderate Risk", "High Risk"]
    )

    filtered_df = df.copy()

    if search_name:
        filtered_df = filtered_df[
            filtered_df["Name"].str.contains(
                search_name, case=False, na=False
            )
        ]

    if risk_filter != "All":
        filtered_df = filtered_df[
            filtered_df["Risk_Level"] == risk_filter
        ]

    st.caption(f"Showing {len(filtered_df)} students")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

elif page == "Student Analysis":

    st.header("Individual Student Profile")

    name = st.selectbox("Select Student", df["Name"])

    student = df[df["Name"] == name].iloc[0]

    st.subheader(f"Student: {name}")

    c1, c2, c3 = st.columns(3)

    c1.metric("Average Marks", round(student["Average_Score"], 2))
    c2.metric("Attendance", f'{student["Attendance"]}%')
    c3.metric("Risk Level", student["Risk_Level"])

    st.divider()

    st.subheader("Subject-wise Performance")

    marks = pd.DataFrame({
        "Subject": ["Maths", "Science", "English"],
        "Marks": [
            student["Maths"],
            student["Science"],
            student["English"]
        ]
    })

    fig = px.bar(
        marks,
        x="Subject",
        y="Marks",
        title=f"{name}'s Academic Performance",
        range_y=[0, 100],
        color="Subject"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Why this Risk Level?")

    reasons = []

    if student["Average_Score"] < 50:
        reasons.append("Average marks are below 50.")

    if student["Attendance"] < 60:
        reasons.append("Attendance is below 60%.")

    if 50 <= student["Average_Score"] < 65:
        reasons.append("Average marks need improvement.")

    if 60 <= student["Attendance"] < 75:
        reasons.append("Attendance needs improvement.")

    if reasons:
        for reason in reasons:
            st.warning(reason)
    else:
        st.success("No major academic risk indicators detected.")

    st.subheader("Personalized Improvement Plan")
        # EARLY WARNING & TEACHER INTERVENTION

    st.divider()

    st.subheader("🚨 Early Warning & Teacher Intervention")

    if student["Risk_Level"] == "High Risk":
        st.error("Immediate teacher intervention recommended.")
        st.write("**Suggested Action:** Arrange a one-to-one mentoring session and contact parents.")

    elif student["Risk_Level"] == "Moderate Risk":
        st.warning("Additional academic support recommended.")
        st.write("**Suggested Action:** Provide extra practice and monitor weekly progress.")

    else:
        st.success("Student is performing satisfactorily.")
        st.write("**Suggested Action:** Continue regular monitoring and encourage consistent performance.")

    st.info(student["Recommendation"])
           # DOWNLOAD STUDENT REPORT

    report = pd.DataFrame([{
        "Student_ID": student["Student_ID"],
        "Name": student["Name"],
        "Maths": student["Maths"],
        "Science": student["Science"],
        "English": student["English"],
        "Average_Score": student["Average_Score"],
        "Attendance": student["Attendance"],
        "Risk_Level": student["Risk_Level"],
        "Risk_Explanation": " ".join(reasons) if reasons else "No major risk indicators",
        "Recommendation": student["Recommendation"]
    }])

    st.download_button(
        label="Download Student Report (CSV)",
        data=report.to_csv(index=False).encode("utf-8"),
        file_name=f"{name}_Academic_Report.csv",
        mime="text/csv"
    )

    
    # PDF REPORT GENERATION

    def create_pdf_report(student, reasons):

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()
        elements = []

        # TITLE
        title_style = styles["Title"]
        title_style.textColor = colors.HexColor("#203765")
        title_style.fontSize = 25

        elements.append(Paragraph("ACADEX", title_style))
        elements.append(Paragraph(
            "ACADEMIC PERFORMANCE REPORT",
            styles["Heading2"]
        ))

        elements.append(Paragraph(
            "<font color='#52627A'>Beyond Marks. Towards Potential.</font>",
            styles["Normal"]
        ))

        elements.append(Spacer(1, 20))

        # STUDENT PROFILE
        elements.append(Paragraph("STUDENT PROFILE", styles["Heading2"]))

        profile_data = [
            ["Student Name", str(student["Name"])],
            ["Student ID", str(student["Student_ID"])]
        ]

        profile_table = Table(profile_data, colWidths=[150, 300])

        profile_table.setStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0FA")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#203765")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 9)
        ])

        elements.append(profile_table)
        elements.append(Spacer(1, 20))

        # PERFORMANCE SUMMARY
        elements.append(Paragraph("PERFORMANCE SUMMARY", styles["Heading2"]))

        summary_data = [
            ["AVERAGE SCORE", "ATTENDANCE", "RISK LEVEL"],
            [
                f"{student['Average_Score']:.2f}%",
                f"{student['Attendance']}%",
                str(student["Risk_Level"])
            ]
        ]

        summary_table = Table(summary_data, colWidths=[150, 150, 150])

        summary_table.setStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#203765")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#EAF0FA")),
            ("TEXTCOLOR", (0, 1), (-1, 1), colors.HexColor("#203765")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 10)
        ])

        elements.append(summary_table)
        elements.append(Spacer(1, 20))

        # SUBJECT PERFORMANCE
        elements.append(Paragraph(
            "SUBJECT-WISE PERFORMANCE",
            styles["Heading2"]
        ))

        subject_data = [
            ["Subject", "Marks"],
            ["Maths", str(student["Maths"])],
            ["Science", str(student["Science"])],
            ["English", str(student["English"])]
        ]

        subject_table = Table(subject_data, colWidths=[225, 225])

        subject_table.setStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#203765")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 9)
        ])

        
        elements.append(subject_table)
        elements.append(Spacer(1, 20))

        
        # SUBJECT PERFORMANCE CHART

        elements.append(Paragraph(
            "PERFORMANCE VISUALIZATION",
            styles["Heading2"]
        ))

        drawing = Drawing(450, 220)

        chart = VerticalBarChart()

        chart.x = 55
        chart.y = 35
        chart.width = 340
        chart.height = 150

        chart.data = [[
            float(student["Maths"]),
            float(student["Science"]),
            float(student["English"])
        ]]

        chart.categoryAxis.categoryNames = [
            "Maths", "Science", "English"
        ]

        chart.valueAxis.valueMin = 0
        chart.valueAxis.valueMax = 100
        chart.valueAxis.valueStep = 20

        chart.barWidth = 35
        chart.groupSpacing = 25

        chart.bars[0].fillColor = colors.HexColor("#38598B")

        chart.categoryAxis.labels.fontSize = 10
        chart.valueAxis.labels.fontSize = 9

        drawing.add(chart)

        elements.append(drawing)
        elements.append(Spacer(1, 20))

        # STUDENT PERFORMANCE INSIGHTS

        elements.append(Paragraph(
            "STUDENT PERFORMANCE INSIGHTS",
            styles["Heading2"]
        ))

        subject_scores = {
            "Maths": float(student["Maths"]),
            "Science": float(student["Science"]),
            "English": float(student["English"])
        }

        strongest_subject = max(subject_scores, key=subject_scores.get)
        weakest_subject = min(subject_scores, key=subject_scores.get)

        strongest_marks = subject_scores[strongest_subject]
        weakest_marks = subject_scores[weakest_subject]

        attendance = float(student["Attendance"])

        if attendance >= 90:
            attendance_status = "Excellent attendance"
        elif attendance >= 75:
            attendance_status = "Satisfactory attendance"
        else:
            attendance_status = "Attendance needs improvement"

        insights = [
            f"<b>Strongest Subject:</b> {strongest_subject} ({strongest_marks:g}/100)",
            f"<b>Subject Needing Improvement:</b> {weakest_subject} ({weakest_marks:g}/100)",
            f"<b>Attendance Insight:</b> {attendance_status} ({attendance:g}%)",
            f"<b>Suggested Focus:</b> Give additional revision time to {weakest_subject}."
        ]

        for insight in insights:
            elements.append(Paragraph(
                insight,
                styles["Normal"]
            ))
            elements.append(Spacer(1, 7))

        elements.append(Spacer(1, 15))

        # RISK ANALYSIS


        elements.append(Paragraph("RISK ANALYSIS", styles["Heading2"]))

        explanation = " ".join(reasons) if reasons else "No major risk indicators detected."

        elements.append(Paragraph(explanation, styles["Normal"]))
        elements.append(Spacer(1, 18))

        # IMPROVEMENT PLAN
        elements.append(Paragraph(
            "PERSONALIZED IMPROVEMENT PLAN",
            styles["Heading2"]
        ))

        elements.append(Paragraph(
            str(student["Recommendation"]),
            styles["Normal"]
        ))

        elements.append(Spacer(1, 30))

        # FOOTER
        elements.append(Paragraph(
            "<font color='#203765'><b>ACADEX | Beyond Marks. Towards Potential.</b></font>",
            styles["Normal"]
        ))

        doc.build(elements)

        buffer.seek(0)

        return buffer.getvalue()

    # PDF DOWNLOAD BUTTON
    st.download_button(
        label="Download Academic Report (PDF)",
        data=create_pdf_report(student, reasons),
        file_name=f"{name}_ACADEX_Report.pdf",
        mime="application/pdf"
    ) 
elif page == "Recommendations":

    st.header("Personalized Study Support")

    st.dataframe(
        df[["Name","Risk_Level","Recommendation"]],
        use_container_width=True
    )

    st.download_button(
        "Download Recommendations CSV",
        df[["Name","Risk_Level","Recommendation"]].to_csv(index=False),
        "acadex_recommendations.csv",
        "text/csv"
    )

st.divider()
st.caption("ACADEX | Estimates are based on sample data and transparent rules.")
