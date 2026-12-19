from pathlib import Path

import plotly.express as px
import streamlit as st

from computations.grade_data import GradeData


st.set_page_config(page_title="Python 101 Grades", page_icon="📊")
#st.title("Python 101 Grades")

data_path = Path(__file__).parent / "data" / "sampledata.csv"

try:
    grades = GradeData(data_path).load()
except (FileNotFoundError, ValueError) as error:
    st.error(f"Could not load the grade data: {error}")
    st.stop()

chart_data = grades.assign(chart_position=5 - grades["grade"])
#tick_values = [tick / 10 for tick in range(41)]
#tick_labels = [f"{5 - value:g}" for value in tick_values]

container = st.container(border=True)

figure = px.bar(
    chart_data,
    x="name",
    y="chart_position",
    labels={"name": "Student", "chart_position": "Grade"},
    title="Grades by Student",
    text="grade",
)
figure.update_traces(textposition="outside", texttemplate="%{text:.1f}")
figure.update_layout(
    height=450,
    xaxis_title="Student",
    yaxis_title="Grade",
)
figure.update_yaxes(
    range=[0, 4.35],
    showgrid=False,
    tickmode="array",
    #tickvals=tick_values,
    #ticktext=tick_labels,
)

#st.plotly_chart(figure, use_container_width=True)
container.plotly_chart(figure, use_container_width=True)