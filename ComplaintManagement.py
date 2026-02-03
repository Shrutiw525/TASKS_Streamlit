import pymysql
import streamlit as st
import pandas as pd 

conn=pymysql.connect(
    host="localhost",
    user="root",
    password="Shruvan@3",
    database="student_db"
)
cursor=conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS complaints (id INT PRIMARY KEY AUTO_INCREMENT,name VARCHAR(100),number INT,category VARCHAR(100),description VARCHAR(100),status VARCHAR(30),created_at DATE)")
conn.commit()

def add_complaint(name,number,category,description,status,created_at):
    cursor.execute("INSERT INTO complaints (name,number,category,description,status,created_at) VALUES (%s,%s,%s,%s,%s,%s)",(name,number,category,description,status,created_at))
    conn.commit()
def view_complaint():
    cursor.execute("SELECT * FROM complaints")
    data=cursor.fetchall()
    st.dataframe(pd.DataFrame(data,columns=["id","name","number","category","description","status","created_at"]))
def update_complaint(status,id):
    cursor.execute("UPDATE complaints SET status=%s where id=%s",(status,id))
    conn.commit()

def main():
    
    st.title("COMPLAINT MANAGEMENT SYSTEM")
    if "section" not in st.session_state:
        st.session_state.section=None
    if st.button("Admin"):
        st.session_state.section="Admin"
    if st.button("User"):
        st.session_state.section="User"

    if st.session_state.section=="Admin":
        menu=["View Complaint","Update Complaint"]
        choice=st.sidebar.radio("Menu",menu)
        if choice=="View Complaint":
            st.subheader("View Complaint")
            view_complaint()
        elif choice=="Update Complaint":
            st.subheader("Update Complaint")
            status=st.selectbox("Select Status",["Open","In Progress","Closed"])
            id=st.number_input("Select Complaint id")
            if st.button("Submit"):
                update_complaint(status,id)
                st.success("Successfully Updated Status")
    if st.session_state.section=="User":
        menu=["Add Complaint"]
        choice=st.sidebar.radio("Menu",menu)
        if choice=="Add Complaint":
            st.subheader("Add Complaint")
            name=st.text_input("Enter name")
            number=st.number_input("Enter your number")
            number=int(number)
            category=st.selectbox("Select Category",["Internet","Workplace","Public Services","Legal Complaints","Personal"])
            description=st.text_area("Enter complaint description")
            status="Open"
            date=st.date_input("Select Date")
            date = date.strftime("%Y-%m-%d")
            if st.button("Submit"):
                add_complaint(name,number,category,description,status,date)
                st.success("Successfully Registered Complaint")

if __name__=="__main__":
    main()