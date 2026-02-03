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

cursor.execute("CREATE TABLE IF NOT EXISTS studentattendance (id INT PRIMARY KEY ,roll_no INT,name VARCHAR(100),class VARCHAR(100))")
cursor.execute("CREATE TABLE IF NOT EXISTS attendance (id INT,student_id INT,FOREIGN KEY (student_id) REFERENCES studentattendance(id),date DATE,status VARCHAR(10))")
cursor.execute("CREATE TABLE IF NOT EXISTS marks (id INT,student_id INT,FOREIGN KEY (student_id) REFERENCES studentattendance(id),subject VARCHAR(100),marks INT)")
conn.commit()
def add_student(id,roll_no,name,clas):
    cursor.execute("INSERT INTO studentattendance (id,roll_no,name,class) VALUES (%s,%s,%s,%s)",(id,roll_no,name,clas))
    conn.commit()
    st.success("Student added successfully!")
def mark_attendance(student_id,date,status):
    cursor.execute("INSERT INTO attendance (student_id,date,status) VALUES (%s,%s,%s)",(student_id,date,status))
    conn.commit()
    st.success("Attendance marked successfully!")
def add_marks(student_id,subject,marks):
    cursor.execute("INSERT INTO marks (student_id,subject,marks) VALUES (%s,%s,%s)",(student_id,subject,marks))
    conn.commit()
    st.success("Marks added successfully!")
def view_attendance():
    cursor.execute("SELECT * FROM attendance ORDER BY student_id ASC")
    data=cursor.fetchall()
    st.dataframe(pd.DataFrame(data,columns=["ID","Student ID","Date","Status"]))
def total_attendance(student_id):
    cursor.execute("SELECT COUNT(*) FROM attendance WHERE student_id=%s AND status='Present'",(student_id,))
    present_count=cursor.fetchone()[0]
    st.write(f"Total Present Days: {present_count}")
def passfail(student_id):
    cursor.execute("SELECT subject,marks FROM marks WHERE student_id=%s",(student_id,))
    data=cursor.fetchall()
    if not data:
        st.error("No marks found for the student.")
        return
    marks=[m[1] for m in data]
    tot=sum(marks)
    if tot>=70:
        st.success(f"Student {student_id} has passed with marks {tot}.")
    else:
        st.error(f"Student {student_id} has failed with marks {tot}.")
def main():
    st.title("STUDENT ATTENDANCE AND MARKS PORTAL")
    menu=["Add Student","Mark Attendance","Add Marks","View Attendance","Total Attendance","Pass/Fail Status"]
    choice=st.sidebar.radio("Menu",menu)
    if choice=="Add Student":
        st.subheader("Add Student")
        id=st.number_input("Enter Student ID")
        roll_no=st.number_input("Enter Roll Number")
        name=st.text_input("Enter Name")
        clas=st.text_input("Enter Class")
        if st.button("Add Student"):
            add_student(id,roll_no,name,clas)
    elif choice=="Mark Attendance":
        st.subheader("Mark Attendance")
        student_id=st.number_input("Enter Student ID")
        date=st.date_input("Select Date")
        status=st.selectbox("Select Status",["Present","Absent"])
        if st.button("Mark Attendance"):
            mark_attendance(student_id,date,status)
    elif choice=="Add Marks":
        st.subheader("Add Marks")
        student_id=st.number_input("Enter Student ID")
        subject=st.text_input("Enter Subject")
        marks=st.number_input("Enter Marks",min_value=0,max_value=100)
        if st.button("Add Marks"):
            add_marks(student_id,subject,marks)             
    elif choice=="View Attendance":
        st.subheader("View Attendance")
        view_attendance()
    elif choice=="Total Attendance":
        st.subheader("Total Attendance")
        student_id=st.number_input("Enter Student ID")
        if st.button("Get Total Attendance"):
            total_attendance(student_id)
    elif choice=="Pass/Fail Status":
        st.subheader("Pass/Fail Status")
        student_id=st.number_input("Enter Student ID")
        if st.button("Check Pass/Fail Status"):
            passfail(student_id)
if __name__=="__main__":
    main()