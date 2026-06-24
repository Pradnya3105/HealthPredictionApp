
import streamlit as st
import pandas as pd
import re
from datetime import date

from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

# -----------------------------
# DATABASE SETUP
# -----------------------------

DATABASE_URL = "sqlite:///patients.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# -----------------------------
# PATIENT MODEL
# -----------------------------

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True)

    full_name = Column(String)
    dob = Column(String)

    email = Column(String, unique=True)

    glucose = Column(Float)
    haemoglobin = Column(Float)
    cholesterol = Column(Float)

    remarks = Column(String)


Base.metadata.create_all(bind=engine)

session = SessionLocal()


# -----------------------------
# AI PREDICTION FUNCTION
# -----------------------------

def get_health_prediction(glucose, haemoglobin, cholesterol):

    if glucose > 140:
        return "High glucose level. Risk of diabetes."

    elif cholesterol > 240:
        return "High cholesterol level. Cardiovascular risk."

    elif haemoglobin < 12:
        return "Low haemoglobin. Possible anemia."

    else:
        return "Blood parameters appear within normal range."


# -----------------------------
# VALIDATION
# -----------------------------

def validate_email(email):

    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

    return re.match(pattern, email)


# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(
    page_title="Health Prediction Application",
    layout="wide"
)

st.title("🏥 Health Prediction Application")


# -----------------------------
# SIDEBAR MENU
# -----------------------------

menu = st.sidebar.selectbox(
    "Menu",
    [
        "Add Patient",
        "View Patients",
        "Edit Patient",
        "Delete Patient"
    ]
)


# -----------------------------
# ADD PATIENT
# -----------------------------

if menu == "Add Patient":

    st.header("➕ Add Patient")

    name = st.text_input("Full Name")

    dob = st.date_input(
        "Date of Birth",
        value=date(2000, 1, 1),
        min_value=date(1900, 1, 1),
        max_value=date.today()
    )

    email = st.text_input("Email Address")

    glucose = st.number_input(
        "Glucose",
        min_value=0.0
    )

    haemoglobin = st.number_input(
        "Haemoglobin",
        min_value=0.0
    )

    cholesterol = st.number_input(
        "Cholesterol",
        min_value=0.0
    )

    if st.button("Save Patient"):

        if not validate_email(email):
            st.error("Invalid Email Address")

        elif name.strip() == "":
            st.error("Name cannot be empty")

        else:

            existing_patient = session.query(Patient).filter(
                Patient.email == email
            ).first()

            if existing_patient:
                st.error(
                    "Patient already exists with this email."
                )

            else:

                remarks = get_health_prediction(
                    glucose,
                    haemoglobin,
                    cholesterol
                )

                patient = Patient(
                    full_name=name,
                    dob=str(dob),
                    email=email,
                    glucose=glucose,
                    haemoglobin=haemoglobin,
                    cholesterol=cholesterol,
                    remarks=remarks
                )

                session.add(patient)
                session.commit()

                st.success(
                    "Patient Saved Successfully"
                )


# -----------------------------
# VIEW PATIENTS
# -----------------------------

elif menu == "View Patients":

    st.header("📋 Patient Records")

    patients = session.query(Patient).all()

    data = []

    for p in patients:

        data.append({
            "ID": p.id,
            "Name": p.full_name,
            "DOB": p.dob,
            "Email": p.email,
            "Glucose": p.glucose,
            "Haemoglobin": p.haemoglobin,
            "Cholesterol": p.cholesterol,
            "Remarks": p.remarks
        })

    df = pd.DataFrame(data)

    if not df.empty:
        st.dataframe(df, width="stretch")
    else:
        st.info("No records found")


# -----------------------------
# EDIT PATIENT
# -----------------------------

elif menu == "Edit Patient":

    st.header("✏️ Edit Patient")

    patients = session.query(Patient).all()

    if patients:

        patient_id = st.selectbox(
            "Select Patient ID",
            [p.id for p in patients]
        )

        patient = session.query(Patient).filter(
            Patient.id == patient_id
        ).first()

        new_name = st.text_input(
            "Full Name",
            value=patient.full_name
        )

        new_email = st.text_input(
            "Email",
            value=patient.email
        )

        new_glucose = st.number_input(
            "Glucose",
            value=float(patient.glucose)
        )

        new_haemoglobin = st.number_input(
            "Haemoglobin",
            value=float(patient.haemoglobin)
        )

        new_cholesterol = st.number_input(
            "Cholesterol",
            value=float(patient.cholesterol)
        )

        if st.button("Update Patient"):

            if not validate_email(new_email):
                st.error("Invalid Email")

            else:

                patient.full_name = new_name
                patient.email = new_email

                patient.glucose = new_glucose
                patient.haemoglobin = new_haemoglobin
                patient.cholesterol = new_cholesterol

                patient.remarks = get_health_prediction(
                    new_glucose,
                    new_haemoglobin,
                    new_cholesterol
                )

                session.commit()

                st.success(
                    "Patient Updated Successfully"
                )

    else:
        st.info("No patients available")


# -----------------------------
# DELETE PATIENT
# -----------------------------

elif menu == "Delete Patient":

    st.header("🗑 Delete Patient")

    patients = session.query(Patient).all()

    if patients:

        delete_id = st.selectbox(
            "Select Patient ID",
            [p.id for p in patients]
        )

        if st.button("Delete Patient"):

            patient = session.query(Patient).filter(
                Patient.id == delete_id
            ).first()

            session.delete(patient)

            session.commit()

            st.success(
                "Patient Deleted Successfully"
            )

    else:
        st.info("No patients available")