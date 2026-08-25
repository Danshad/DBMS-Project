from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt
from HospitalDatabase import HospitalDatabase  # Assumed HospitalDatabase class for DB management


class UI(QtWidgets.QMainWindow):
    def __init__(self):
        super(UI, self).__init__()
        uic.loadUi('MainWindow.ui', self)

        # Populate data tables
        self.populate_patient_table()
        self.populate_doctor_table()

        # Connect buttons to their respective methods
        self.insert_patient_button.clicked.connect(self.insert_patient)
        self.update_patient_button.clicked.connect(self.update_patient)
        
    def populate_patient_table(self):
        """s
        Populates the patient table with data from the database.
        """
        patients_data = HospitalDatabase.get_patients()  # Fetch patients from database
        for row_index, patient in enumerate(patients_data):
            self.patient_table.insertRow(row_index)
            for col_index, value in enumerate(patient):
                item = QTableWidgetItem(str(value))
                self.patient_table.setItem(row_index, col_index, item)

        header = self.patient_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)

    def populate_doctor_table(self):
        """
        Populates the doctor table with data from the database.
        """
        doctors_data = HospitalDatabase.get_doctors()  # Fetch doctors from database
        for row_index, doctor in enumerate(doctors_data):
            self.doctor_table.insertRow(row_index)
            for col_index, value in enumerate(doctor):
                item = QTableWidgetItem(str(value))
                self.doctor_table.setItem(row_index, col_index, item)

        header = self.doctor_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)

    def insert_patient(self):
        """
        Opens a form for adding a new patient to the database.
        """
        self.insert_form = InsertPatientForm()  # Assuming a form is defined elsewhere for patient insertion
        self.insert_form.show()

    def update_patient(self):
        """
        Opens a form for updating patient data.
        """
        selected_patient = self.patient_table.selectedItems()
        if selected_patient:
            patient_id = selected_patient[0].text()  # Assuming patient ID is in the first column
            self.update_form = UpdatePatientForm(patient_id)  # Pass selected ID to form
            self.update_form.show()


class InsertPatientForm(QtWidgets.QWidget):
    def __init__(self):
        super(InsertPatientForm, self).__init__()
        uic.loadUi('InsertPatientForm.ui', self)

        # Connect form fields to DB insertion method
        self.submit_button.clicked.connect(self.submit_patient)

    def submit_patient(self):
        """
        Inserts the new patient into the database.
        """
        patient_name = self.patient_name_input.text()
        age = self.age_input.text()
        doctor_id = self.doctor_id_input.text()

        # Insert into the database
        HospitalDatabase.insert_patient(patient_name, age, doctor_id)
        self.close()


class UpdatePatientForm(QtWidgets.QWidget):
    def __init__(self, patient_id):
        super(UpdatePatientForm, self).__init__()
        uic.loadUi('UpdatePatientForm.ui', self)

        # Pre-fill form fields with current patient data
        self.patient_id = patient_id
        self.populate_form()

        # Connect form fields to DB update method
        self.update_button.clicked.connect(self.update_patient)

    def populate_form(self):
        """
        Populate the update form with current data for the patient.
        """
        patient_data = HospitalDatabase.get_patient_by_id(self.patient_id)
        self.patient_name_input.setText(patient_data['name'])
        self.age_input.setText(patient_data['age'])
        self.doctor_id_input.setText(patient_data['doctor_id'])

    def update_patient(self):
        """
        Updates patient data in the database.
        """
        updated_name = self.patient_name_input.text()
        updated_age = self.age_input.text()
        updated_doctor_id = self.doctor_id_input.text()

        HospitalDatabase.update_patient(self.patient_id, updated_name, updated_age, updated_doctor_id)
        self.close()
