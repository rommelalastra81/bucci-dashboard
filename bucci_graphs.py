from pathlib import Path

import plotly.express as px
import streamlit as st

from computations.attendance_data import AttendanceData

st.set_page_config(page_title="Attendance Data", page_icon="📊")

data_path = Path(__file__).parent / "data" / "sampledata.csv"
dates_data = ["01-09-2027", "01-16-2027", "01-23-2027", "01-30-2027"]
try:
    attendance = AttendanceData(data_path).load_data(dates=dates_data)
except (FileNotFoundError, ValueError) as error:
    st.error(f"Could not load the attendance data: {error}")
    st.stop()

container = st.container(border=True)

fig = px.line(x=dates_data, y=attendance, title="Attendance per week", labels={"x": "Date", "y": "Attendees"})
container.plotly_chart(fig, use_container_width=True)


