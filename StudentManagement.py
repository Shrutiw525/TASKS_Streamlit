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
# cursor.execute("ALTER TABLE students ADD COLUMN subject VARCHAR(100), marks INT;")
# conn.commit()

def add_student(id,name,age,subject,marks):
    cursor.execute("INSERT INTO students (id,name,age,subject,marks) VALUES (%s,%s,%s,%s,%s)",(id,name,age,subject,marks))
    conn.commit()
    st.success("Student added successfully!")
def view_student():
    cursor.execute("SELECT * FROM students")
    data=cursor.fetchall()
    st.dataframe(pd.DataFrame(data,columns=["ID","Name","Age","Subject","Marks"]))
def update_student(id,subject,marks):
    cursor.execute("UPDATE students SET marks =%s WHERE id=%s AND subject=%s",(marks,id,subject))
    conn.commit()
    st.success("Student updated successfully!")
def delete_student(id):
    cursor.execute("DELETE FROM students WHERE id=%s",id)
    conn.commit()
    st.success("Student deleted successfully!")
def status(id):
    cursor.execute("SELECT marks FROM students WHERE id=%s",id)
    total=cursor.fetchone()
    if total is None:
        st.error("Student not found.")
        return
    total=total[0]
    if total>=50:
        st.success(f"Student {id} has passed with marks {total}.")
        passed=1
        failed=0
    else:
        st.error(f"Student {id} has failed with marks {total}.")
        passed=0
        failed=1    
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots()
    ax.pie(
        [passed,failed],
        labels=["Pass","Fail"],
        autopct='%1.1f%%',
        colors=["green","red"])
    st.pyplot(fig)

def main():
    st.title("Student Management System")
    menu=["Add Student","View Students","Update Student","Delete Student","Check Status"]
    choice=st.sidebar.radio("Menu",menu)
    if choice=="Add Student":
        st.subheader("Add Student")
        id=st.number_input("Enter Student ID")
        name=st.text_input("Enter Student Name")
        age=st.number_input("Enter Student Age",min_value=1,max_value=100)
        subject=st.text_input("Enter Subject")
        marks=st.number_input("Enter Marks",min_value=0,max_value=100)
        if st.button("Add"):
            add_student(id,name,age,subject,marks)
    elif choice=="View Students":
        st.subheader("View Students")
        view_student()  
    elif choice=="Update Student":
        st.subheader("Update Student")
        id=st.number_input("Enter Student ID")
        subject=st.text_input("Enter Subject")
        marks=st.number_input("Enter New Marks",min_value=0,max_value=100)
        if st.button("Update"):
            update_student(id,subject,marks)
    elif choice=="Delete Student":
        st.subheader("Delete Student")
        id=st.number_input("Enter Student ID")
        if st.button("Delete"):
            delete_student(id)
    elif choice=="Check Status":
        st.subheader("Check Student Status")
        id=st.number_input("Enter Student ID")
        if st.button("Check Status"):
            status(id)
if __name__=="__main__":
    main()