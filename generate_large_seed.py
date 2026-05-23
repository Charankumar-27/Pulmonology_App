# generate_large_seed.py
# This script populates the database with a large amount of sample data for testing.
# To run this script:
# 1. Make sure you have Faker installed: pip install Faker
# 2. Run from the terminal: python generate_large_seed.py

import datetime
import random
from faker import Faker
from app import create_app
from models import db, Patient, PFT

# Create an app instance to work with the database
app = create_app()
fake = Faker()

def generate_large_seed_data(num_patients=300):
    """Generates and populates the database with a large number of patient records."""

    print(f"Starting to generate {num_patients} patient records...")

    # A list of plausible symptoms and diagnoses for variety
    symptoms_list = [
        "Persistent cough and shortness of breath.",
        "Wheezing, especially during exertion.",
        "Chronic chest tightness and mucus production.",
        "Difficulty breathing, frequent respiratory infections.",
        "Fatigue and unintended weight loss.",
        "Swelling in ankles, feet or legs."
    ]
    diagnoses_list = [
        "COPD Stage I", "COPD Stage II", "COPD Stage III", "Chronic Bronchitis",
        "Emphysema", "Allergic Asthma", "Non-Allergic Asthma", "Bronchiectasis"
    ]
    medications_list = [
        "Albuterol, Tiotropium", "Budesonide, Formoterol", "Salmeterol, Fluticasone",
        "Ipratropium bromide", "Theophylline", "Roflumilast"
    ]

    for i in range(num_patients):
        # --- Create Patient Data ---
        gender = random.choice(["Male", "Female"])
        name = fake.name_male() if gender == "Male" else fake.name_female()
        age = random.randint(40, 85)
        smoking_status = random.choice(['Never Smoked', 'Former Smoker', 'Current Smoker'])
        pack_years = 0
        if smoking_status == 'Former Smoker':
            pack_years = random.randint(5, 40)
        elif smoking_status == 'Current Smoker':
            pack_years = random.randint(10, 60)
        
        new_patient = Patient(
            uhid=f'UHID-{1000 + i}',
            name=name,
            age=age,
            gender=gender,
            contact=fake.phone_number(),
            symptoms=random.choice(symptoms_list),
            medical_history=random.choice(["Hypertension", "Diabetes Type 2", "Coronary Artery Disease", "None"]),
            medications=random.choice(medications_list),
            final_diagnosis=random.choice(diagnoses_list),
            treatment_plan="Standard departmental protocol.",
            smoking_status=smoking_status,
            pack_years=pack_years,
            history_of_asthma=random.choice(['No', 'Yes'])
        )
        db.session.add(new_patient)
        db.session.commit() # Commit to get the new_patient.id for the PFT record

        # --- Create Associated PFT Records ---
        for _ in range(random.randint(1, 3)): # Each patient gets 1 to 3 PFT records
            fvc = round(random.uniform(2.5, 5.0), 2)
            # Make FEV1 realistically lower than FVC
            fev1 = round(random.uniform(1.5, fvc * 0.9), 2)
            ratio = round(fev1 / fvc, 2) if fvc > 0 else 0
            test_date = fake.date_between(start_date='-2y', end_date='today')

            pft_record = PFT(
                patient_id_fk=new_patient.id,
                test_date=test_date,
                fvc=fvc,
                fev1=fev1,
                fev1_fvc_ratio=ratio
            )
            db.session.add(pft_record)
        
        # Commit all PFTs for the current patient
        db.session.commit()

        # Print progress
        print(f"Generated patient {i + 1}/{num_patients}: {name}")

    print(f"\nSuccessfully generated and saved {num_patients} patient records to the database.")


if __name__ == '__main__':
    with app.app_context():
        # Check if the database is already heavily populated
        if Patient.query.count() > 50:
            print("Database already contains a large amount of data. Aborting seed.")
        else:
            generate_large_seed_data()
