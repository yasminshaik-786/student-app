import streamlit as st
import pandas as pd
import json
import os
import plotly.express as px

# --- DATA HANDLING ---
DB_FILE = 'students_db.json'

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# --- APP CONFIG ---
st.set_page_config(page_title="Student Result Portal", layout="wide")
data = load_data()

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Add Student", "Search & Manage"])

# --- PAGE 1: DASHBOARD ---
if page == "Dashboard":
    st.title("🎓 Student Performance Dashboard")
    
    if not data:
        st.info("No data available. Please add students from the sidebar.")
    else:
        df = pd.DataFrame(data)
        
        # Key Metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Students", len(df))
        col2.metric("Average %", f"{df['percentage'].mean():.2f}%")
        col3.metric("Top Performer", df.loc[df['percentage'].idxmax()]['name'])

        st.divider()

        # Visualizations
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Marks Distribution")
            fig = px.bar(df, x="name", y=["math", "science", "english"], barmode="group")
            st.plotly_chart(fig, use_container_width=True)
        
        with c2:
            st.subheader("Grade Split")
            fig2 = px.pie(df, names="grade", hole=0.4)
            st.plotly_chart(fig2, use_container_width=True)

# --- PAGE 2: ADD STUDENT ---
elif page == "Add Student":
    st.title("📝 Enter New Result")
    
    with st.form("entry_form"):
        name = st.text_input("Student Full Name")
        roll = st.text_input("Roll Number")
        
        c1, c2, c3 = st.columns(3)
        m = c1.number_input("Math", 0, 100)
        s = c2.number_input("Science", 0, 100)
        e = c3.number_input("English", 0, 100)
        
        submitted = st.form_submit_button("Save Result")
        
        if submitted:
            if name and roll:
                total = m + s + e
                perc = round((total / 300) * 100, 2)
                
                # Grade Logic
                if perc >= 90: g = 'A+'
                elif perc >= 80: g = 'A'
                elif perc >= 70: g = 'B'
                else: g = 'C'

                new_entry = {
                    "name": name, "roll": roll, 
                    "math": m, "science": s, "english": e,
                    "total": total, "percentage": perc, "grade": g
                }
                data.append(new_entry)
                save_data(data)
                st.success(f"Record for {name} saved!")
            else:
                st.error("Please fill in all fields.")

# --- PAGE 3: SEARCH & MANAGE ---
elif page == "Search & Manage":
    st.title("🔍 Search Records")
    if data:
        df = pd.DataFrame(data)
        search = st.text_input("Search by Name or Roll Number")
        
        if search:
            filtered_df = df[df['name'].str.contains(search, case=False) | df['roll'].str.contains(search)]
            st.table(filtered_df)
        else:
            st.dataframe(df, use_container_width=True)
            
        if st.button("Clear All Records"):
            save_data([])
            st.rerun()
    else:
        st.warning("No records to show.")