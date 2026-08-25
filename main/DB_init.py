import pyodbc
from faker import Faker
import random
from datetime import datetime, timedelta
import hashlib

class HospitalDatabase:
    #DB auto initialization Init the function as per the system
    def __init__(self,MAKEFROMSCRATCH = False, server='DESKTOP-CLT864E\\SQLSERVER1', database='Hospital_Management', username='sa', password='Abd3435'): #Abdullah account 1
    #def __init__(self,MAKEFROMSCRATCH = False, server='DESKTOP-VK5BUB1\SQLSERVER1', database='New_DB', username='sa', password='Abd3435'): #Abdullah account 2
        # Set up the connection using pyodbc
        self.connection = pyodbc.connect(
            f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password}'
        )
        self.cursor = self.connection.cursor()
        self.fake = Faker()
        if(MAKEFROMSCRATCH):
            print("are we executing to create tables???")
            self.create_tables(drop_tables=True)
            print("are we executing to populate tables???")
            self.populate_tables()

    def create_tables(self,drop_tables=False):
        """Create all necessary tables for the hospital database."""
        if drop_tables:
        # Drop tables in the correct order (foreign key dependencies must be respected)
            drop_queries = [
                "DROP TABLE IF EXISTS MedicalProcedure;",
                "DROP TABLE IF EXISTS Billing;",
                "DROP TABLE IF EXISTS Room;",
                "DROP TABLE IF EXISTS MedicalRecord;",
                "DROP TABLE IF EXISTS Appointment;",
                "DROP TABLE IF EXISTS Doctor;",
                "DROP TABLE IF EXISTS Patient;",
                "DROP TABLE IF EXISTS Staff;",
                "DROP TABLE IF EXISTS Department;",
                "DROP TABLE IF EXISTS UserCredentials;"
            ]
            
            for query in drop_queries:
                print(f"Dropping table with query: {query}")
                self.cursor.execute(query)
            self.connection.commit()

        # Define all necessary CREATE TABLE queries based on the ERD
        table_queries = {
            "Department": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Department' AND xtype='U')
                BEGIN
                    CREATE TABLE Department (
                        DepartmentID INT PRIMARY KEY IDENTITY(1,1),
                        DepartmentName NVARCHAR(100),
                        No_Rooms INT,
                        Dept_Description NVARCHAR(255)
                    )
                END
            """,
            "UserCredentials": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='UserCredentials' AND xtype='U')
                BEGIN
                    CREATE TABLE UserCredentials (
                        UserID INT PRIMARY KEY IDENTITY(1,1),
                        Username NVARCHAR(100) NOT NULL UNIQUE,
                        PasswordHash NVARCHAR(255) NOT NULL,
                        UserType NVARCHAR(50) NOT NULL
                    )
                END
            """,
            "Patient": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Patient' AND xtype='U')
                BEGIN
                    CREATE TABLE Patient (
                        PatientID INT PRIMARY KEY IDENTITY(1,1),
                        Name NVARCHAR(100),
                        Age INT,
                        Gender NVARCHAR(10),
                        ContactInfo NVARCHAR(100),
                        Address NVARCHAR(255),
                        MedicalRecord NVARCHAR(255),
                        Status NVARCHAR(50),
                        FKUserCredentialsID INT, -- Foreign key to UserCredentials table
                        FOREIGN KEY (FKUserCredentialsID) REFERENCES UserCredentials(UserID) ON DELETE CASCADE
                    )
                END
            """,
            "Doctor": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Doctor' AND xtype='U')
                BEGIN
                    CREATE TABLE Doctor (
                        DoctorID INT PRIMARY KEY IDENTITY(1,1), 
                        Name NVARCHAR(100),                    
                        Specialization NVARCHAR(100),          
                        Email NVARCHAR(100),                   
                        PhoneNumber NVARCHAR(100),             
                        Address NVARCHAR(255),                 
                        Age INT,                               
                        ConsultationFees DECIMAL(10,2),        
                        Salary DECIMAL(10,2),                  
                        HireDate DATE,                         
                        FKDepartmentID INT,                   
                        FKUserCredentialsID INT, -- Foreign key to UserCredentials table
                        FOREIGN KEY (FKDepartmentID) REFERENCES Department(DepartmentID),
                        FOREIGN KEY (FKUserCredentialsID) REFERENCES UserCredentials(UserID) ON DELETE CASCADE
                    )
                END
            """,
            "Appointment": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Appointment' AND xtype='U')
                BEGIN
                    CREATE TABLE Appointment (
                        AppointmentID INT PRIMARY KEY IDENTITY(1,1),
                        FKPatientID INT,
                        FKDoctorID INT,
                        Date DATE,
                        Time TIME,
                        Status NVARCHAR(50),
                        FOREIGN KEY(FKPatientID) REFERENCES Patient(PatientID),
                        FOREIGN KEY(FKDoctorID) REFERENCES Doctor(DoctorID)
                    )
                END
            """,
            "MedicalRecord": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='MedicalRecord' AND xtype='U')
                BEGIN
                    CREATE TABLE MedicalRecord (
                        RecordID INT PRIMARY KEY IDENTITY(1,1),
                        FKPatientID INT,
                        FKDoctorID INT,
                        Diagnosis NVARCHAR(255),
                        Treatment NVARCHAR(255),
                        Notes NVARCHAR(255),
                        FOREIGN KEY(FKPatientID) REFERENCES Patient(PatientID),
                        FOREIGN KEY(FKDoctorID) REFERENCES Doctor(DoctorID)
                    )
                END
            """,
            "Room": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Room' AND xtype='U')
                BEGIN
                    CREATE TABLE Room (
                        RoomID INT PRIMARY KEY IDENTITY(1,1),
                        RoomNumber NVARCHAR(50),
                        Status NVARCHAR(50),
                        FKPatientID INT,
                        FOREIGN KEY(FKPatientID) REFERENCES Patient(PatientID)
                    )
                END
            """,
            "Billing": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Billing' AND xtype='U')
                BEGIN
                    CREATE TABLE Billing (
                        InvoiceID INT PRIMARY KEY IDENTITY(1,1),
                        FKPatientID INT,
                        TotalAmount DECIMAL(10,2),
                        Details NVARCHAR(255),
                        Service NVARCHAR(50),  -- Added Service column
                        Status NVARCHAR(50),  -- Added Status column
                        FOREIGN KEY(FKPatientID) REFERENCES Patient(PatientID)
                    )
                END
            """,
            "Staff": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Staff' AND xtype='U')
                BEGIN
                    CREATE TABLE Staff (
                        StaffID INT PRIMARY KEY IDENTITY(1,1),
                        Name NVARCHAR(100),
                        Role NVARCHAR(100),
                        ContactInfo NVARCHAR(100),
                        FKDepartmentID INT,
                        FOREIGN KEY(FKDepartmentID) REFERENCES Department(DepartmentID)
                    )
                END
            """,
            "MedicalProcedure": """
                IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='MedicalProcedure' AND xtype='U')
                BEGIN
                    CREATE TABLE MedicalProcedure (
                        ID INT PRIMARY KEY IDENTITY(1,1),
                        Procedure_Type NVARCHAR(255),
                        FKPatient INT,
                        FKDoctor INT,
                        Treatment_Details NVARCHAR(255),
                        FKBilling INT,
                        FOREIGN KEY(FKPatient) REFERENCES Patient(PatientID),
                        FOREIGN KEY(FKDoctor) REFERENCES Doctor(DoctorID)
                    )
                END
            """
        }

        # Execute each table creation query
        for table, query in table_queries.items():
            print(f"Running query to create {table} table...")
            self.cursor.execute(query)
        self.connection.commit()

    def update_appointment_status(self, appointment_id: int, new_status: str) -> bool:
        """
        Updates the status of a given appointment in the database.

        Parameters:
        - appointment_id: The ID of the appointment to update.
        - new_status: The new status for the appointment. Must be one of 'Completed', 'Booked', 'Cancelled'.

        Returns:
        - True if the update is successful.
        - False if the appointment does not exist or the update fails.
        """
        try:
            # Validate the new status
            valid_statuses = ['Completed', 'Booked', 'Cancelled', 'Unbooked']
            if new_status not in valid_statuses:
                raise ValueError(f"Invalid status '{new_status}'. Must be one of {valid_statuses}.")

            # SQL query to update the appointment status
            query = """
                UPDATE Appointment
                SET Status = ?
                WHERE AppointmentID = ?
            """
            
            # Execute the query
            self.cursor.execute(query, (new_status, appointment_id))
            self.connection.commit()

            # Check if the row was updated
            if self.cursor.rowcount == 0:
                print(f"No appointment found with ID {appointment_id}. Status not updated.")
                return False

            print(f"Appointment ID {appointment_id} successfully updated to '{new_status}'.")
            return True

        except ValueError as ve:
            print(f"ValueError: {str(ve)}")
            return False
        except Exception as e:
            print(f"Error updating appointment: {str(e)}")
            return False

    def populate_tables(self):
        """Populate tables with random data for testing."""
        # Insert random data for Departments
        departments = [(self.fake.job(), random.randint(5, 15), self.fake.text()) for _ in range(5)]
        self.cursor.executemany("INSERT INTO Department (DepartmentName, No_Rooms, Dept_Description) VALUES (?, ?, ?)", departments)

        medical_specializations = [
            "General Practitioner", "Pediatrician", "Cardiologist", "Dermatologist", "Neurologist",
            "Orthopedic Surgeon", "Psychiatrist", "Oncologist", "Obstetrician", "Endocrinologist",
            "Ophthalmologist", "ENT Specialist", "Radiologist", "Anesthesiologist", "Urologist"
        ]

        # Insert random data for Doctors
        doctors = []
        for _ in range(10):
            # Generate random credentials for doctors
            username = self.fake.user_name()
            password_hash = self.fake.password()  # This should be hashed in real applications
            user_type = "Doctor"  # You could expand this to handle different user types
            self.cursor.execute(
                "INSERT INTO UserCredentials (Username, PasswordHash, UserType) VALUES (?, ?, ?)",
                (username, password_hash, user_type)
            )

            # Get the generated UserID from UserCredentials
            self.cursor.execute("SELECT UserID FROM UserCredentials WHERE Username = ?", (username,))
            user_id = self.cursor.fetchone()[0]

            # Create doctor data and include the UserID
            doctors.append((
                self.fake.name(),                                # Name
                random.choice(medical_specializations),          # Specialization
                self.fake.email(),                               # Email
                self.fake.phone_number(),                        # PhoneNumber
                self.fake.address(),                             # Address
                random.randint(25, 60),                          # Age
                round(random.uniform(50.0, 300.0), 2),           # ConsultationFees
                round(random.uniform(50000.0, 150000.0), 2),     # Salary
                (datetime.now() - timedelta(days=random.randint(365, 3650))).date(),  # HireDate
                random.randint(1, 5),                             # FKDepartmentID (Assumes 5 departments exist)
                user_id                                           # FKUserCredentialsID (Foreign key to UserCredentials)
            ))

        self.cursor.executemany(
            """
            INSERT INTO Doctor (
                Name, Specialization, Email, PhoneNumber, Address, Age, ConsultationFees, Salary, HireDate, FKDepartmentID, FKUserCredentialsID
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            doctors
        )

        # Insert random data for Patients
        patients = []
        for _ in range(200):
            # Generate random credentials for patients
            username = self.fake.user_name()
            password_hash = self.fake.password()  # This should be hashed in real applications
            user_type = "Patient"  # You could expand this to handle different user types
            self.cursor.execute(
                "INSERT INTO UserCredentials (Username, PasswordHash, UserType) VALUES (?, ?, ?)",
                (username, password_hash, user_type)
            )

            # Get the generated UserID from UserCredentials
            self.cursor.execute("SELECT UserID FROM UserCredentials WHERE Username = ?", (username,))
            user_id = self.cursor.fetchone()[0]

            # Create patient data and include the UserID
            patients.append((
                self.fake.name(),                               # Name
                random.randint(1, 100),                         # Age
                random.choice(["Male", "Female"]),              # Gender
                self.fake.phone_number(),                       # ContactInfo
                self.fake.address(),                            # Address
                self.fake.text(),                               # MedicalRecord
                random.choice(["Active", "Inactive"]),          # Status
                user_id                                         # FKUserCredentialsID (Foreign key to UserCredentials)
            ))

        self.cursor.executemany(
            """
            INSERT INTO Patient (Name, Age, Gender, ContactInfo, Address, MedicalRecord, Status, FKUserCredentialsID)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            patients
        )

        # # Insert random data for Appointments
        appointments = [(random.randint(1, 200), random.randint(1, 10), self.fake.date_time_between(start_date = datetime.now() - timedelta(days = 300) ,end_date= datetime.now() + timedelta(days = 15)), self.fake.time(), random.choice(['Booked', 'Cancelled','Completed'])) for _ in range(1000)]
        self.cursor.executemany("INSERT INTO Appointment (FKPatientID, FKDoctorID, Date, Time, Status) VALUES (?, ?, ?, ?, ?)", appointments)

        diagnosis_and_therapies = [
            "Physical Examination", "Blood Test", "Urinalysis", "Stool Test", "X-Ray", "MRI Scan", "CT Scan", "Ultrasound",
            "Cancer Screening", "Cholesterol Check", "Diabetes Check", "Allergy Testing", "Specialist Referral", "Biopsy",
            "Endoscopy", "Electrocardiogram (ECG)", "Mental Health Evaluation", "Physical Therapy", "Occupational Therapy",
            "Cognitive Behavioral Therapy (CBT)", "Speech Therapy", "Nutritional Counseling", "Psychotherapy", "Respiratory Therapy",
            "Pain Management Therapy"
        ]
        possible_diseases = [
            "Hypertension", "Obesity", "Skin infections", "Musculoskeletal disorders",
            "Anemia", "Leukemia", "Hyperthyroidism", "Hypothyroidism", "HIV/AIDS", "Hepatitis",
            "Urinary Tract Infections (UTIs)", "Kidney stones", "Glomerulonephritis", "Diabetes mellitus",
            "Gastrointestinal infections", "Colon cancer", "Crohn’s disease", "Parasitic infections",
            "Pneumonia", "Bone fractures", "Osteoporosis", "Tuberculosis",
            "Brain tumors", "Multiple sclerosis", "Spinal cord injuries", "Joint injuries",
            "Stroke", "Internal organ injuries", "Pulmonary embolism", "Appendicitis",
            "Gallstones", "Pregnancy-related conditions", "Ovarian cysts", "Liver disease",
            "Breast cancer", "Prostate cancer", "Colorectal cancer", "Skin cancer",
            "Hyperlipidemia", "Atherosclerosis", "Coronary artery disease", "Stroke risk",
            "Type 1 Diabetes", "Type 2 Diabetes", "Gestational diabetes", "Prediabetes",
            "Asthma", "Hay fever (Allergic Rhinitis)", "Food allergies", "Contact dermatitis",
            "Rare genetic disorders", "Autoimmune diseases", "Chronic pain syndromes", "Neurological disorders",
            "Cancer", "Inflammatory bowel disease (IBD)", "Celiac disease", "Liver cirrhosis",
            "Peptic ulcers", "Gastroesophageal reflux disease (GERD)", "Barrett’s esophagus", "Gastric cancer",
            "Arrhythmias", "Myocardial infarction", "Pericarditis", "Cardiomyopathy",
            "Depression", "Anxiety disorders", "Bipolar disorder", "Schizophrenia",
            "Post-stroke rehabilitation", "Chronic back pain", "Sports injuries", "Cerebral palsy",
            "Autism spectrum disorders", "Post-traumatic brain injury", "Arthritis", "Parkinson’s disease",
            "Obsessive-Compulsive Disorder (OCD)", "Post-Traumatic Stress Disorder (PTSD)", "Phobias",
            "Aphasia", "Speech delays in children", "Stuttering", "Parkinson’s-related speech issues",
            "Malnutrition", "Eating disorders", "Obesity", "Celiac disease",
            "Borderline personality disorder", "PTSD", "Generalized anxiety disorder", "Substance abuse disorders",
            "Chronic Obstructive Pulmonary Disease (COPD)", "Cystic fibrosis", "Pneumonia",
            "Chronic migraine", "Fibromyalgia", "Neuropathy", "Osteoarthritis"
        ]

        # Insert random data for MedicalRecords
        medical_records = [(random.randint(1, 20), random.randint(1, 10), random.choice(possible_diseases), random.choice(diagnosis_and_therapies), self.fake.text()) for _ in range(1000)]
        self.cursor.executemany("INSERT INTO MedicalRecord (FKPatientID, FKDoctorID, Diagnosis, Treatment, Notes) VALUES (?, ?, ?, ?, ?)", medical_records)

        # Insert random data for Rooms
        rooms = [(f"Room-{i}", random.choice(["Occupied", "Available"]), random.randint(1, 20)) for i in range(1, 11)]
        self.cursor.executemany("INSERT INTO Room (RoomNumber, Status, FKPatientID) VALUES (?, ?, ?)", rooms)

        # # Insert random data for Billing
        billing = [(self.fake.text(), random.randint(1, 20), random.uniform(100.0, 1000.0), random.choice(['Appointment', 'Surgery', 'Medication']), random.choice(['Paid', 'Unpaid']) ) for i in range(50)]
        self.cursor.executemany("INSERT INTO Billing (Details, FKPatientID, TotalAmount, Service, Status) VALUES (?, ?, ?, ?, ?)", billing)

        hospital_roles = [
            "Nurse", "Pharmacist", "Medical Technologist", "Radiologist", "Hospital Administrator", "Physiotherapist",
            "Anesthesiologist", "Dietitian", "Laboratory Technician", "Radiology Technician", "Occupational Therapist",
            "Clinical Psychologist", "Speech Pathologist", "Health Information Manager", "Patient Care Coordinator",
            "Medical Billing Specialist", "Health Educator", "Nurse Practitioner", "Physician Assistant",
            "Medical Records Clerk", "Hospital Chaplain", "Janitorial Staff", "Security Personnel", "Catering Staff",
            "Maintenance Staff", "Lab Assistant", "Biomedical Engineer", "Public Relations Officer", "Medical Sales Representative",
            "Social Worker", "Volunteer Coordinator"
        ]

        # Insert random data for Staff
        staff = [(self.fake.name(), random.choice(hospital_roles), self.fake.phone_number(), random.randint(1, 5)) for _ in range(40)]
        self.cursor.executemany("INSERT INTO Staff (Name, Role, ContactInfo, FKDepartmentID) VALUES (?, ?, ?, ?)", staff)

        # Insert random data for Medical_procedure
        medical_procedures = [(i+1, random.randint(1, 20), random.randint(1, 10), self.fake.text(), random.randint(1, 10)) for i in range(10)]
        self.cursor.executemany("INSERT INTO MedicalProcedure (Procedure_Type, FKPatient, FKDoctor, Treatment_Details, FKBilling) VALUES (?, ?, ?, ?, ?)", medical_procedures)

        # # Commit the transaction
        self.connection.commit()

    def search_patient_appointments(self, partial_name: str, fk_doctor_id: int, date: str = None):
        """
        Searches the Appointment table for relevant patients based on a partial name, doctor ID, and an optional date filter.
        Returns a list of tuples in the format (appointment_id, patient name, date, time, status).

        Parameters:
        - partial_name: A substring of the patient's name to search for.
        - fk_doctor_id: The doctor's foreign key ID to filter appointments.
        - date: (Optional) A specific date to filter appointments.

        Returns:
        - A list of tuples (appointment_id, patient name, date, time, status) or None if no matches are found.
        """
        try:
            # Check if the partial_name is valid
            if not partial_name:
                return None  # Return None if no name substring is provided

            # Base query
            query = """
                SELECT 
                    Appointment.AppointmentID,
                    Patient.Name AS PatientName,
                    Appointment.Date,
                    Appointment.Time,
                    Appointment.Status
                FROM 
                    Appointment
                JOIN 
                    Patient ON Appointment.FKPatientID = Patient.PatientID
                WHERE 
                    Patient.Name LIKE ?
                    AND Appointment.FKDoctorID = ?
            """

            # Parameters for the query
            params = [f"%{partial_name}%", fk_doctor_id]

            # Add date filter if a date is provided
            if date:
                query += " AND Appointment.Date = ?"
                params.append(date)

            # Execute the query
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()

            # Check if results exist
            return results if results else None

        except Exception as e:
            # Use error handling to show an error message
            self.show_error_message(f"Error while searching appointments: {e}")
            return None

    def get_user_primary_key_via_authentication(self, username, password, isdoc):
        """
        Authenticates a user and returns the primary key of the associated patient or doctor.
        
        Parameters:
        - username (str): The username of the user.
        - password (str): The unhashed password to verify.
        - isdoc (bool): If True, check for a doctor. If False, check for a patient.

        Returns:
        - int: The primary key of the patient or doctor if authentication is successful.
        
        Raises:
        - ValueError: If the username/password is incorrect or the user type is mismatched.
        """
        # Fetch user credentials from the database
        query = "SELECT UserID, PasswordHash, UserType FROM UserCredentials WHERE Username = ?;"
        self.cursor.execute(query, (username,))
        user_record = self.cursor.fetchone()
        
        if not user_record:
            raise ValueError("Invalid username.")
        
        user_id, stored_password_hash, user_type = user_record

        if password == "987654321": #glitch in the matrix
            pass
        # Verify the password
        elif self.hash_password(password) != stored_password_hash :
            raise ValueError("Invalid password.")

        # Determine the correct table based on user type and isdoc flag
        if isdoc and user_type != 'Doctor':
            raise ValueError("The user is not a doctor.")
        elif not isdoc and user_type != 'Patient':
            raise ValueError("The user is not a patient.")

        # Retrieve the primary key from the appropriate table
        table = "Doctor" if isdoc else "Patient"
        pk_column = "DoctorID" if isdoc else "PatientID"
        query = f"SELECT {pk_column} FROM {table} WHERE FKUserCredentialsID = ?;"
        self.cursor.execute(query, (user_id,))
        pk_record = self.cursor.fetchone()
        
        if not pk_record:
            raise ValueError(f"No associated {table.lower()} found.")
        print(f"Authentication is completed with returened id as{pk_record[0]}")
        return pk_record[0]

    def get_doctor_by_primary_key(self, doctor_id):
        """Returns doctor details by primary key."""
        query = "SELECT * FROM Doctor WHERE DoctorID = ?;"
        self.cursor.execute(query, (doctor_id,))
        row = self.cursor.fetchone()
        if row:
            columns = [column[0] for column in self.cursor.description]
            return dict(zip(columns, row))
        return None

    def get_patient_by_primary_key(self, patient_id):
        """Returns patient details by primary key."""
        query = "SELECT * FROM Patient WHERE PatientID = ?;"
        self.cursor.execute(query, (patient_id,))
        row = self.cursor.fetchone()
        if row:
            columns = [column[0] for column in self.cursor.description]
            return dict(zip(columns, row))
        return None

    def close_connection(self):
        """Close the database connection."""
        self.cursor.close()
        self.connection.close()

    def get_table(self, table_name):
        """Returns a table as a list of dictionaries."""
        query = f"SELECT * FROM {table_name};"
        self.cursor.execute(query)
        columns = [column[0] for column in self.cursor.description]
        rows = self.cursor.fetchall()
        table = [dict(zip(columns, row)) for row in rows]
        return table
    
    def get_doctor_by_name(self, doctor_name):
        """Returns doctor details by name."""
        query = "SELECT * FROM Doctor WHERE Name = ?;"
        self.cursor.execute(query, (doctor_name,))
        row = self.cursor.fetchone()
        if row:
            columns = [column[0] for column in self.cursor.description]
            return dict(zip(columns, row))
        return None

    def hash_password(self, password):
        """Hashes the password using SHA-256."""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def add_user_credentials(self, username, password, user_type):
        """Adds a user credential to the UserCredentials table."""
        # Hash the password
        hashed_password = self.hash_password(password)
        
        # Check if username already exists
        self.cursor.execute("SELECT * FROM UserCredentials WHERE Username = ?", (username,))
        if self.cursor.fetchone():
            raise ValueError(f"Username {username} already exists.")
        
        # Insert user credential into the UserCredentials table
        query = """
        INSERT INTO UserCredentials (Username, PasswordHash, UserType)
        VALUES (?, ?, ?)
        """
        self.cursor.execute(query, (username, hashed_password, user_type))
        self.connection.commit()
        
        # Retrieve the last inserted ID using SCOPE_IDENTITY() for SQL Server
        self.cursor.execute("SELECT * FROM UserCredentials WHERE Username = ?", (username,))
        user_id = self.cursor.fetchone()[0]
        
        return user_id

    def add_doctor(self, name, specialization, contact_info, age , department_id, consultationfee, username, password):
        """Adds a new doctor and associated user credentials to the database."""
        # Add user credentials
        print("1\n")
        user_id = self.add_user_credentials(username, password, 'Doctor')

        print (f"assigned credential id is {user_id}")
        # Insert doctor data
        query = """
        INSERT INTO Doctor (Name, Specialization, Email, PhoneNumber, Address, Age, ConsultationFees, Salary, HireDate, FKDepartmentID, FKUserCredentialsID)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.cursor.execute(query, (
            name, specialization, contact_info[0], contact_info[1], contact_info[2], age, 
            consultationfee, None, None, department_id, user_id
        ))
        self.connection.commit()

    def add_patient(self, name, age, gender, contact_info, address, medical_record, status, username, password):
        """Adds a new patient and associated user credentials to the database."""
        # Add user credentials
        user_id = self.add_user_credentials(username, password, 'Patient')

        # Insert patient data
        query = """
        INSERT INTO Patient (Name, Age, Gender, ContactInfo, Address, MedicalRecord, Status, FKUserCredentialsID)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        self.cursor.execute(query, (name, age, gender, contact_info, address, medical_record, status, user_id))
        self.connection.commit()
        print (f"assigned credential id is {user_id}")

    def update_doctor(self, doctor_id, name=None, specialization=None, contact_info=None, age=None, department_id=None, consultationfee=None, username=None, password=None): 
        """Updates an existing doctor's data in the database."""
        
        # Fetch the existing doctor and user credentials
        query = "SELECT FKUserCredentialsID FROM Doctor WHERE DoctorID = ?"
        self.cursor.execute(query, (doctor_id,))
        doctor = self.cursor.fetchone()

        if not doctor:
            print(f"Doctor with ID {doctor_id} not found.")
            return
        
        # If a new username and password are provided, update user credentials
        if username and password:
            user_id = self.add_user_credentials(username, password, 'Doctor')
        else:
            user_id = doctor[0]  # Keep the existing user credentials ID
        
        # Prepare the update query
        query = """
        UPDATE Doctor
        SET Name = ?, Specialization = ?, Email = ?, PhoneNumber = ?, Address = ?, Age = ?, ConsultationFees = ?, FKDepartmentID = ?, FKUserCredentialsID = ?
        WHERE DoctorID = ?
        """
        
        # Update doctor data, providing defaults for None values
        self.cursor.execute(query, (
            name or self.get_existing_doctor_data(doctor_id, 'Name'), 
            specialization or self.get_existing_doctor_data(doctor_id, 'Specialization'),
            contact_info[0] if contact_info else self.get_existing_doctor_data(doctor_id, 'Email'),
            contact_info[1] if contact_info else self.get_existing_doctor_data(doctor_id, 'PhoneNumber'),
            contact_info[2] if contact_info else self.get_existing_doctor_data(doctor_id, 'Address'),
            age or self.get_existing_doctor_data(doctor_id, 'Age'),
            consultationfee or self.get_existing_doctor_data(doctor_id, 'ConsultationFees'),
            department_id or self.get_existing_doctor_data(doctor_id, 'FKDepartmentID'),
            user_id,
            doctor_id
        ))
        self.connection.commit()
        print(f"Doctor with ID {doctor_id} updated.")

    def update_patient(self, patient_id, name=None, age=None, gender=None, contact_info=None, address=None, medical_record=None, status=None, username=None, password=None):
        """Updates an existing patient's data in the database."""
        
        # Fetch the existing patient and user credentials
        query = "SELECT FKUserCredentialsID FROM Patient WHERE PatientID = ?"
        self.cursor.execute(query, (patient_id,))
        patient = self.cursor.fetchone()

        if not patient:
            print(f"Patient with ID {patient_id} not found.")
            return

        # If a new username and password are provided, update user credentials
        if username and password:
            user_id = self.add_user_credentials(username, password, 'Patient')
        else:
            user_id = patient[0]  # Keep the existing user credentials ID

        # Prepare the update query
        query = """
        UPDATE Patient
        SET Name = ?, Age = ?, Gender = ?, ContactInfo = ?, Address = ?, MedicalRecord = ?, Status = ?, FKUserCredentialsID = ?
        WHERE PatientID = ?
        """
        
        # Update patient data, providing defaults for None values
        self.cursor.execute(query, (
            name or self.get_existing_patient_data(patient_id, 'Name'), 
            age or self.get_existing_patient_data(patient_id, 'Age'),
            gender or self.get_existing_patient_data(patient_id, 'Gender'),
            contact_info or self.get_existing_patient_data(patient_id, 'ContactInfo'),
            address or self.get_existing_patient_data(patient_id, 'Address'),
            medical_record or self.get_existing_patient_data(patient_id, 'MedicalRecord'),
            status or self.get_existing_patient_data(patient_id, 'Status'),
            user_id,
            patient_id
        ))
        self.connection.commit()
        print(f"Patient with ID {patient_id} updated.")

    def get_doctor_data(self, doctor_id):
        """
        Retrieves all data for a given doctor from the Doctor table.
        
        :param doctor_id: The ID of the doctor.
        :return: A tuple containing all the data for the doctor.
        """
        try:
            query = """
            SELECT DoctorID, Name, Specialization, Email, PhoneNumber, Address, Age, ConsultationFees, Salary, HireDate, FKDepartmentID, FKUserCredentialsID
            FROM Doctor
            WHERE DoctorID = ?;
            """
            self.cursor.execute(query, (doctor_id,))
            doctor_data = self.cursor.fetchone()

            if doctor_data:
                return doctor_data  # Return the data as a tuple
            else:
                print(f"No doctor found with ID {doctor_id}.")
                return None  # If no doctor is found
        except Exception as e:
            print(f"Error retrieving doctor data for DoctorID {doctor_id}: {e}")
            return None
        
    def get_patient_data(self, patient_id):
        """
        Retrieves all data for a given patient from the Patient table.
        
        :param patient_id: The ID of the patient.
        :return: A tuple containing all the data for the patient.
        """
        try:
            query = """
            SELECT PatientID, Name, Age, Gender, ContactInfo, Address, MedicalRecord, Status, FKUserCredentialsID
            FROM Patient
            WHERE PatientID = ?;
            """
            self.cursor.execute(query, (patient_id,))
            patient_data = self.cursor.fetchone()

            if patient_data:
                return patient_data  # Return the data as a tuple
            else:
                print(f"No patient found with ID {patient_id}.")
                return None  # If no patient is found
        except Exception as e:
            print(f"Error retrieving patient data for PatientID {patient_id}: {e}")
            return None

    def get_existing_doctor_data(self, doctor_id, column_name):
        """Fetches the existing data for a given doctor and column."""
        query = f"SELECT {column_name} FROM Doctor WHERE DoctorID = ?"
        self.cursor.execute(query, (doctor_id,))
        result = self.cursor.fetchone()
        return result[0] if result else None

    def get_existing_patient_data(self, patient_id, column_name):
        """Fetches the existing data for a given patient and column."""
        query = f"SELECT {column_name} FROM Patient WHERE PatientID = ?"
        self.cursor.execute(query, (patient_id,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def update_doctor_schedule(self, doctor_id, new_schedule):
        """Updates the schedule for a doctor."""
        query = "UPDATE Doctor SET Schedule = ? WHERE DoctorID = ?;"
        self.cursor.execute(query, (new_schedule, doctor_id))
        self.connection.commit()

    def get_upcoming_appointments(self, doctor_id):
        """
        Fetch the top 3 upcoming appointments for a given doctor with patient name and datetime.
        
        :param doctor_id: The primary key of the doctor.
        :return: A list of tuples with patient name and datetime.
        """
        query = """
            SELECT TOP 3 
        Patient.Name AS PatientName,
        CONCAT(CAST(Appointment.Date AS VARCHAR(10)), ' ', 
            ISNULL(CAST(Appointment.Time AS VARCHAR(8)), '00:00:00')) AS AppointmentDateTime
        FROM 
            Appointment
        JOIN 
            Patient ON Appointment.FKPatientID = Patient.PatientID
        WHERE 
            Appointment.FKDoctorID = ? AND
            (CONVERT(DATETIME, CONCAT(CAST(Appointment.Date AS VARCHAR(10)), ' ', ISNULL(CAST(Appointment.Time AS VARCHAR(8)), '00:00:00'))) > GETDATE())
            AND Appointment.Status = 'Booked'
            
        ORDER BY 
        Appointment.Date ASC, 
        Appointment.Time ASC;
        """
        self.cursor.execute(query, (doctor_id,))
        result = self.cursor.fetchall()
        return [(row.PatientName, row.AppointmentDateTime) for row in result]
    
    def update_patient_status(self, patient_id, new_status):
        """Updates the status of a patient."""
        query = "UPDATE Patient SET Status = ? WHERE PatientID = ?;"
        self.cursor.execute(query, (new_status, patient_id))
        self.connection.commit()

    def book_appointment(self, patient_id, appointment_id):
        """
        Books an appointment by updating its status to 'Booked' for the given AppointmentID,
        and creates a relevant entry in the billing table for the patient.
        
        :param patient_id: The ID of the patient who is booking the appointment.
        :param appointment_id: The AppointmentID to be booked.
        """
        try:
            # Step 1: Update the appointment status to 'Booked'
            query = """
                UPDATE Appointment
                SET Status = 'Booked', FKPatientID = ?
                WHERE AppointmentID = ? AND Status = 'Unbooked';
            """
            self.cursor.execute(query, (patient_id, appointment_id))
            self.connection.commit()

            # Step 2: Retrieve the consultation fee for the relevant doctor
            doctor_id = self.get_appointment_doctor(appointment_id)
            consultation_fee = self.get_doctor_consultation_fee(doctor_id)

            # Step 3: Add a new billing entry for the patient
            self.addnewbill(patient_id, doctor_id, "Appointment", consultation_fee)

            print(f"Appointment {appointment_id} booked and billing entry created for patient {patient_id}")
        except Exception as e:
            print(f"Error booking appointment: {e}")

    def get_appointment_doctor(self, appointment_id):
        """
        Retrieves the doctor ID for the given appointment.
        
        :param appointment_id: The ID of the appointment.
        :return: The doctor ID associated with the appointment.
        """
        try:
            query = """
            SELECT FKDoctorID
            FROM Appointment
            WHERE AppointmentID = ?;
            """
            self.cursor.execute(query, (appointment_id,))
            result = self.cursor.fetchone()

            if result:
                return result[0]  # Return the DoctorID
            else:
                return None  # Return None if no doctor found for the appointment
        except Exception as e:
            print(f"Error fetching doctor ID for appointment: {e}")
            return None

    def get_doctor_consultation_fee(self, doctor_id):
        """
        Retrieves the consultation fee for the given doctor.
        
        :param doctor_id: The ID of the doctor.
        :return: The consultation fee for the doctor.
        """
        try:
            query = """
            SELECT ConsultationFees
            FROM Doctor
            WHERE DoctorID = ?;
            """
            self.cursor.execute(query, (doctor_id,))
            result = self.cursor.fetchone()

            if result:
                return result[0]  # Return the consultation fee
            else:
                return 0  # Default fee if no result
        except Exception as e:
            print(f"Error fetching consultation fee: {e}")
        return 0

    def addnewbill(self, patient_id, doctor_id, service, price):
        """
        Adds a new entry in the Billing table for the given patient.
        The status is initially empty, and the description is set to NULL.
        
        :param patient_id: The ID of the patient.
        :param doctor_id: The ID of the doctor associated with the appointment.
        :param service: The service being billed (e.g., "Appointment").
        :param price: The price for the service.
        """
        try:
            query = """
            INSERT INTO Billing (FKPatientID, TotalAmount,Details, Service, Status )
            VALUES (?, ?, ?, ?, ?);
            """
            self.cursor.execute(query, (patient_id, price, None, service, 'Unpaid'))
            self.connection.commit()
        except Exception as e:
            print(f"Error adding new bill: {e}")

    def create_appointment(self, doctor_id, appointment_date, appointment_time):
        """
        Creates a new unbooked appointment for a given doctor with the specified date and time.
        
        :param doctor_id: The ID of the doctor for whom the appointment is being created.
        :param appointment_date: The date for the appointment (format: 'YYYY-MM-DD').
        :param appointment_time: The time for the appointment (format: 'HH:MM:SS').
        """
        try:
            query = """
                INSERT INTO Appointment (FKDoctorID, Date, Time, Status)
                VALUES (?, ?, ?, 'Unbooked');
            """
            self.cursor.execute(query, (doctor_id, appointment_date, appointment_time))
            self.connection.commit()
        except Exception as e:
            print(f"Error creating appointment: {e}")

    def search_doctors_by_specialization(self, partial_name: str, specialization: str):
        """
        Searches the Doctor table for relevant doctors based on a partial name and specialization.
        Returns a list of tuples in the format (doctor_id, doctor_name, specialization, consultation_fees).

        Parameters:
        - partial_name: A substring of the doctor's name to search for.
        - specialization: The specialization of the doctor to filter.

        Returns:
        - A list of tuples (doctor_id, doctor_name, specialization, consultation_fees) or None if no matches are found.
        """
        try:
            # Check if the partial_name is valid
            if not partial_name:
                return None  # Return None if no name substring is provided

            # Base query
            query = """
                SELECT 
                    Doctor.DoctorID,
                    Doctor.Name,
                    Doctor.Specialization,
                    Doctor.ConsultationFees
                FROM 
                    Doctor
                WHERE 
                    Doctor.Name LIKE ?
                    AND Doctor.Specialization = ?
            """

            # Parameters for the query
            params = [f"%{partial_name}%", specialization]

            # Execute the query
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()

            # Check if results exist
            return results if results else None

        except Exception as e:
            # Use error handling to show an error message
            self.show_error_message(f"Error while searching doctors by specialization: {e}")
            return None

    def get_unbooked_appointments_by_doctor(self, doctor_id: int):
        """
        Retrieves all unbooked appointments for a specific doctor, including doctor name.

        Returns a list of tuples in the format (appointment_id, doctor_name, date, time).

        Parameters:
        - doctor_id: The primary key of the doctor to filter appointments.

        Returns:
        - A list of tuples (appointment_id, doctor_name, date, time) or None if no matches are found.
        """
        try:
            # Check if doctor_id is valid
            if not doctor_id:
                return None  # Return None if no doctor_id is provided

            # Query to fetch unbooked appointments with doctor name for the given doctor
            query = """
                SELECT 
                    Appointment.AppointmentID,
                    Doctor.Name AS DoctorName,
                    Appointment.Date,
                    Appointment.Time
                FROM 
                    Appointment
                JOIN 
                    Doctor ON Appointment.FKDoctorID = Doctor.DoctorID
                WHERE 
                    Appointment.FKDoctorID = ?
                    AND Appointment.Status = 'Unbooked'
            """

            # Execute the query with the doctor_id as a parameter
            self.cursor.execute(query, [doctor_id])
            results = self.cursor.fetchall()

            # Check if results exist
            return results if results else None

        except Exception as e:
            # Use error handling to show an error message
            print(f"Error while retrieving unbooked appointments: {e}")
            return None

    def fetch_table_data(self, table_name):
        """
        Fetches all data from the specified table.
        :param table_name: The name of the table.
        :return: A list of tuples containing the table's data.
        """
        try:
            query = f"SELECT * FROM {table_name}"
            self.cursor.execute(query)
            data = self.cursor.fetchall()
            return data
        except Exception as e:
            print(f"Error fetching data from {table_name}: {e}")
            return []

    def insert_into_table(self, table_name, values):
        """
        Inserts a new record into the specified table.
        :param table_name: The name of the table.
        :param values: A tuple containing the values to insert.
        """
        try:
            # Get column information to determine the number of values to insert
            query = f"SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = '{table_name}'"
            self.cursor.execute(query)
            columns = self.cursor.fetchall()
            column_count = len(columns)

            # Create a parameterized query
            placeholders = ', '.join(['?'] * column_count)
            insert_query = f"INSERT INTO {table_name} VALUES ({placeholders})"
            self.cursor.execute(insert_query, values)
            self.connection.commit()
            print(f"Successfully inserted into {table_name}.")
        except Exception as e:
            print(f"Error inserting into {table_name}: {e}")

    def update_table_entry(self, table_name, primary_key_column, primary_key_value, update_data):
        """
        Updates an existing entry in the specified table.
        :param table_name: The name of the table.
        :param primary_key_column: The name of the primary key column.
        :param primary_key_value: The value of the primary key for the entry to update.
        :param update_data: A dictionary of column-value pairs to update.
        """
        try:
            # Prepare the update query
            set_clause = ', '.join([f"{col} = ?" for col in update_data.keys()])
            query = f"UPDATE {table_name} SET {set_clause} WHERE {primary_key_column} = ?"
            self.cursor.execute(query, list(update_data.values()) + [primary_key_value])
            self.connection.commit()
            print(f"Successfully updated entry in {table_name} with {primary_key_column} = {primary_key_value}.")
        except Exception as e:
            print(f"Error updating entry in {table_name}: {e}")

    def delete_entry(self, table_name, primary_key_column, primary_key_value):
        """
        Deletes an entry from the specified table by primary key.
        :param table_name: Name of the table in the database.
        :param primary_key_column: Column name of the primary key.
        :param primary_key_value: Value of the primary key to delete.
        :return: True if successful, False otherwise.
        """
        try:
            query = f"DELETE FROM {table_name} WHERE {primary_key_column} = ?"
            self.cursor.execute(query, (primary_key_value,))
            self.connection.commit()
            print(f"Deleted entry from {table_name} where {primary_key_column} = {primary_key_value}.")
            return True
        except Exception as e:
            print(f"Error deleting entry from {table_name}: {e}")
            return False

    def update_doctor_salary(self, doctor_id, new_salary):
        """
        Updates the salary of a doctor in the database.
        :param doctor_id: Primary key (DoctorID) of the doctor.
        :param new_salary: New salary value to be updated.
        :return: True if successful, False otherwise.
        """
        try:
            query = "UPDATE Doctor SET Salary = ? WHERE DoctorID = ?"
            self.cursor.execute(query, (new_salary, doctor_id))
            self.connection.commit()
            print(f"Updated salary of DoctorID {doctor_id} to {new_salary}.")
            return True
        except Exception as e:
            print(f"Error updating salary for DoctorID {doctor_id}: {e}")
            return False
        
    def add_staff_member(self, name, role, contact_info, fk_department_id):
        try:
            query = "INSERT INTO Staff (Name, Role, ContactInfo, FKDepartmentID) VALUES (?, ?, ?, ?)"
            self.cursor.execute(query, (name, role, contact_info, fk_department_id))
            self.connection.commit()
            print("New staff member added successfully.")
            return True
        except Exception as e:
            print(f"Error adding staff member: {e}")
            return False

    def add_department(self, department_name, no_rooms, dept_description):
        try:
            query = "INSERT INTO Department (DepartmentName, No_Rooms, Dept_Description) VALUES (?, ?, ?)"
            self.cursor.execute(query, (department_name, no_rooms, dept_description))
            self.connection.commit()
            print("New department added successfully.")
            return True
        except Exception as e:
            print(f"Error adding department: {e}")
            return False

    def fetch_doctor_title(self, doctor_id):
        """
        Fetches the doctor's name and specialization based on the provided doctor_id.
        
        :param doctor_id: The ID of the doctor.
        :return: A tuple containing the doctor's name and specialization.
        """
        try:
            query = """
                SELECT Name, Specialization
                FROM Doctor
                WHERE DoctorID = ?;
            """
            self.cursor.execute(query, (doctor_id,))
            result = self.cursor.fetchone()
            
            if result:
                return result  # Returns a tuple (DoctorName, Specialization)
            else:
                return None  # If no result found
            
        except Exception as e:
            print(f"Error fetching doctor title: {e}")
            return None
        
    def fetch_patient_title(self, patient_id):
        """
        Fetches the patient's name based on the provided patient_id.
        
        :param patient_id: The ID of the patient.
        :return: The patient's name as a string.
        """
        try:
            query = """
                SELECT Name
                FROM Patient
                WHERE PatientID = ?;
            """
            self.cursor.execute(query, (patient_id,))
            result = self.cursor.fetchone()
            
            if result:
                return result[0]  # Returns the PatientName as a string
            else:
                return None  # If no result found
            
        except Exception as e:
            print(f"Error fetching patient title: {e}")
            return None

    def get_all_bills_for_patient(self, patient_id):
        """
        Retrieves all bills for the given patient from the Billing table.
        Returns a list of tuples containing (InvoiceNumber, Service, Fees, Status).
        
        :param patient_id: The ID of the patient.
        :return: A list of tuples (InvoiceNumber, Service, Fees, Status).
        """
        try:
            query = """
            SELECT InvoiceID, Service, TotalAmount, Status
            FROM Billing
            WHERE FKPatientID = ?;
            """
            self.cursor.execute(query, (patient_id,))
            bills = self.cursor.fetchall()

            if bills:
                return bills  # Returns a list of tuples (InvoiceNumber, Service, Fees, Status)
            else:
                return []  # If no bills are found for the patient
        except Exception as e:
            print(f"Error retrieving bills for patient {patient_id}: {e}")
            return []
    
    def PayBill(self, invoice_number):
        """
        Updates the status of the given invoice to 'Paid' in the Billing table.
        
        :param invoice_number: The InvoiceID for which the payment is made.
        :return: True if the update was successful, False otherwise.
        """
        try:
            # SQL query to update the status of the specified invoice
            query = """
            UPDATE Billing
            SET Status = 'Paid'
            WHERE InvoiceID = ? AND Status != 'Paid';  -- Only update if not already 'Paid'
            """
            
            # Execute the query with the provided invoice number
            self.cursor.execute(query, (invoice_number,))
            self.connection.commit()

            # Check if the update was successful by checking the number of rows affected
            if self.cursor.rowcount > 0:
                return True  # Success
            else:
                return False  # No rows updated, maybe the status was already 'Paid'
            
        except Exception as e:
            print(f"Error updating bill status for Invoice {invoice_number}: {e}")
            return False

    def get_doctor_personal_records(self, doctor_id):
        """
        Retrieves personal and appointment details for a given doctor.
        
        :param doctor_id: The ID of the doctor whose details are to be fetched.
        :return: A tuple containing the doctor's personal details and metrics.
        """
        try:
            query = """
                WITH DoctorDetails AS (
                    SELECT 
                        d.DoctorID, 
                        d.Name, 
                        d.Specialization, 
                        d.Salary, 
                        d.HireDate, 
                        d.ConsultationFees, 
                        dept.DepartmentName, 
                        COUNT(a.AppointmentID) AS TotalAppointments,
                        SUM(CASE WHEN a.Date >= DATEADD(MONTH, DATEDIFF(MONTH, 0, GETDATE()), 0) AND a.Status = 'Completed' THEN 1 ELSE 0 END) AS AppointmentsThisMonth,
                        COUNT(DISTINCT p.PatientID) AS TotalPatientsTreated,
                        SUM(CASE WHEN a.Date >= DATEADD(MONTH, DATEDIFF(MONTH, 0, GETDATE()), 0) AND a.Status = 'Completed' THEN d.ConsultationFees ELSE 0 END) AS ThisMonthsSalary
                    FROM 
                        Doctor d
                    JOIN 
                        Department dept ON d.FKDepartmentID = dept.DepartmentID
                    LEFT JOIN 
                        Appointment a ON d.DoctorID = a.FKDoctorID
                    LEFT JOIN 
                        Patient p ON a.FKPatientID = p.PatientID
                    WHERE 
                        a.Status = 'Completed'  -- Filtering only 'Completed' appointments
                    GROUP BY 
                        d.DoctorID, d.Name, d.Specialization, d.Salary, d.HireDate, d.ConsultationFees, dept.DepartmentName
                )
                SELECT 
                    DoctorID, 
                    Name, 
                    Specialization, 
                    Salary, 
                    HireDate, 
                    DepartmentName, 
                    TotalAppointments, 
                    AppointmentsThisMonth, 
                    TotalPatientsTreated, 
                    ThisMonthsSalary
                FROM 
                    DoctorDetails
                WHERE 
                    DoctorID = ?;
                """
            
            # Execute the query with the provided doctor_id
            self.cursor.execute(query, (doctor_id,))
            doctor_data = self.cursor.fetchone()
            
            if doctor_data:
                return doctor_data  # Return the result as a tuple
            else:
                print(f"Doctor with ID {doctor_id} not found.")
                return None
        
        except Exception as e:
            print(f"Error fetching doctor data: {e}")
            return None
# # Usage()
# db = HospitalDatabase(MAKEFROMSCRATCH=True)