from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QWidget, QStackedWidget,QApplication,QMessageBox,QTableWidgetItem
from PyQt6.QtGui import QStandardItem, QStandardItemModel
from PyQt6.QtCore import QDate
# from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QHeaderView,
import sys
from PyQt6.QtCore import pyqtSlot

from DB_init import HospitalDatabase

class DoctorWindow(QtWidgets.QMainWindow):

    def __init__(self, doctor_pk,db: HospitalDatabase):
        print("iinitialization attempt?")
        super(DoctorWindow, self).__init__()
        print("win creation error?")
        self.doctor_pk = doctor_pk
        self.db: HospitalDatabase = db
        print("db passed?")
        self.init_ui()
        print("ui init?")

    def init_ui(self):
        # Load the Doctor window UI
        uic.loadUi('Doctor.ui', self)  # Replace with the actual UI file
        self.setWindowTitle(f"Doctor Dashboard - ID: {self.doctor_pk}")
        self.titleLabel.setText(f"Hi Doctor")
        print("attempting to init page 1")
        self._initialize_page1()

        #===================page 1===========================
        self.SetAvailibilityButton.clicked.connect(self._initialize_page2)
        self.appointmentCentreButton2.clicked.connect(self._initialize_page3)
        self.DoctorRecords.clicked.connect(self._initialize_page4)
        self.Logout_button.clicked.connect(self.return_to_homepage)
        #===================page 1 end=======================

        #===================page 2=======================
        self.setAvailabilityButton.clicked.connect(self.set_doctor_availability)
        self.Back_frm_availibity.clicked.connect(self._initialize_page1)
        #===================page 2 end=======================

        #===================page 3=======================
        self.appointmentpatient.textChanged.connect(self.populate_appointments_table)
        self.Aptcentre_to_home.clicked.connect(self._initialize_page1)
        self.appointments_table.itemSelectionChanged.connect(lambda: self.AppointmentStatusGroup.setEnabled(bool(self.appointments_table.selectedItems())))

        #======================P4==================
        self.Doctor_Back_Button.clicked.connect(self._initialize_page1)

        # Connect the button to show confirmation before updating status
        self.completeAppointmentButton.clicked.connect(
            lambda: self.show_confirmation_message(
                self.db.update_appointment_status, self.appointments_table.selectedItems()[0].text(), "Completed"
            )
        )
        self.cancelAppointmentButton.clicked.connect(
            lambda: self.show_confirmation_message(
                self.db.update_appointment_status, self.appointments_table.selectedItems()[0].text(), "Cancelled"
            )
        )
        #====================page 3 end===================

        print(f"Doctor window initialized for Doctor ID: {self.doctor_pk}")

    def populate_top_appointments(self, data):
        # Debug: Check the type and length of the data
        print(f"Received data: {data}")
        print(f"Data type is: {type(data)}")
        print(f"Data length is: {len(data)}")  # Correcting the incorrect 'length' method call

        # Check if data is a list
        if not isinstance(data, list):
            print("Error: Provided data is not a list.")
            return

        # Debug: Check the contents of each tuple in the data
        for index, row in enumerate(data):
            if not isinstance(row, tuple):
                print(f"Error: Item at index {index} is not a tuple: {row}")
                return
            
            if len(row) != 2:  # Ensure each tuple has exactly two elements (name and time)
                print(f"Error: Tuple at index {index} does not have exactly two elements: {row}")
                return

            patient_name, appointment_time = row
            # Check that the patient name is a non-empty string
            if not isinstance(patient_name, str) or not patient_name.strip():
                print(f"Error: Invalid patient name at index {index}: {patient_name}")
            
            # Check that the appointment time is a non-empty string
            if not isinstance(appointment_time, str) or not appointment_time.strip():
                print(f"Error: Invalid appointment time at index {index}: {appointment_time}")

        # Clear the existing model (optional, if re-populating)
        if self.UpcomingAppointmentTable.model():
            self.UpcomingAppointmentTable.model().clear()

        # Create a new model
        model = QStandardItemModel()

        # Set headers
        model.setHorizontalHeaderLabels(["Patient Name", "Appointment Time"])

        # Add data to the model
        for row in data:
            items = [QStandardItem(str(item)) for item in row]  # Handles tuples directly
            model.appendRow(items)

        # Set the model to the patient table
        self.UpcomingAppointmentTable.setModel(model)

    def _initialize_page1(self):
        self.stackedWidget.setCurrentIndex(0)
        self.populate_top_appointments(self.db.get_upcoming_appointments(self.doctor_pk))
        self.populate_doctor_title()

        print("Initializing page 1...")

    def _initialize_page2(self):
        self.stackedWidget.setCurrentIndex(1)
       
        print("Initializing page 2...")

    def _initialize_page3(self):
        self.stackedWidget.setCurrentIndex(2)
        self.populate_appointments_table()
        

        print("Initializing page 3...")

    def _initialize_page4(self):
        self.stackedWidget.setCurrentIndex(3)
        self.populate_doctor_details()
        print("Initializing page 4...")

    def set_doctor_availability(self):
        """
        Reads the date and time from the calendar and time edit widgets, then calls the create_appointment
        function to set the doctor's availability. Shows error or success messages as appropriate.
        """
        try:
            # Read the selected date from QCalendarWidget
            selected_date = self.calendar_widget.selectedDate().toString("yyyy-MM-dd")  # Adjust to your format
            
            # Read the selected time from QTimeEdit
            selected_time = self.time_edit_widget.time().toString("HH:mm:ss")  # Adjust to your format
            
            # Get the doctor ID (assumed to be stored in the class or passed as a parameter)
            doctor_id = self.doctor_pk  # Ensure you have this value set somewhere
            
            # Call create_appointment function with the collected parameters
            self.db.create_appointment(doctor_id, selected_date, selected_time)
            
            # Show success message after successfully setting the availability
            self.show_success_message(f"Availability set for Doctor ID {doctor_id} on {selected_date} at {selected_time}.")

        except Exception as e:
            # If an exception occurs, display an error message
            self.show_error_message(f"An error occurred while setting the availability: {str(e)}")
        
    def show_error_message(self, message):
        """Display an error message dialog."""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setText(message)
        msg.setWindowTitle("Error")
        msg.exec()

    def show_success_message(self, message):
        """Display a success message dialog."""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(message)
        msg.setWindowTitle("Success")
        msg.exec()

    def populate_appointments_table(self):
        """
        Populates the QTableWidget with appointment data based on the search query.
        Uses self.appointmentpatient for the patient's partial name and
        checks self.filterdatecheckBox to determine whether to filter by date from self.appointmentdate.
        """
        try:
            # Get the partial patient name from the input widget
            partial_name = self.appointmentpatient.text().strip()

            # Validate the partial name
            if not partial_name:
                # self.show_error_message("Patient name cannot be empty.")
                return

            # Check if date filtering is enabled
            filter_by_date = self.filterdatecheckBox.isChecked()
            date = None
            if filter_by_date:
                date = self.appointmentdate.date().toString("yyyy-MM-dd")

            # Fetch the appointments data from the search query
            appointments = self.db.search_patient_appointments(partial_name, self.doctor_pk, date)

            # Reset the table structure
            self.appointments_table.clear()
            self.appointments_table.setRowCount(0)
            self.appointments_table.setColumnCount(5)
            self.appointments_table.setHorizontalHeaderLabels(
                ["Appointment ID", "Patient Name", "Date", "Time", "Status"]
            )

            # If no data is returned, show a message and return
            if not appointments:
                self.appointments_table.setRowCount(1)
                self.appointments_table.setItem(0, 0, QTableWidgetItem("No results found"))
                return

            # Populate the table with the returned data
            for row_idx, appointment in enumerate(appointments):
                self.appointments_table.insertRow(row_idx)  # Add a new row
                for col_idx, value in enumerate(appointment):
                    self.appointments_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

            # Show a success message
            print("Search possibly successful")

        except Exception as e:
            # Handle exceptions and show an error message
            self.show_error_message(f"An error occurred while populating the table: {e}")

    def show_confirmation_message(self, action_function, *args, **kwargs):
        """
        Displays a confirmation dialog with 'Confirm' and 'Cancel' buttons.
        If 'Confirm' is pressed, calls the provided action_function with the given arguments.
        
        Parameters:
        - action_function: The function to call if 'Confirm' is pressed.
        - *args, **kwargs: Arguments and keyword arguments for the action_function.
        """
        try:
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Question)
            msg.setText("Are you sure you want to perform this action?")
            msg.setWindowTitle("Confirmation")
            msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

            response = msg.exec()
            if response == QMessageBox.StandardButton.Yes:
                # Call the action function with provided arguments
                result = action_function(*args, **kwargs)
                if result:
                    self.show_success_message("Action completed successfully.")
                else:
                    self.show_error_message("Action could not be completed.")
            else:
                print("Action cancelled by the user.")
        except Exception as e:
            self.show_error_message(f"An error occurred: {str(e)}")

    def populate_doctor_title(self):
        """
        Populates the doctor's title (name and specialization).
        
        :param doctor_id: The ID of the doctor.
        """
        doctor_title = self.db.fetch_doctor_title(self.doctor_pk)
        print (f"doc title is {doctor_title}")
        if doctor_title:
            self.titleLabel.setText(f"Hi Dr. {doctor_title[0]}")  # Set Doctor's name
            self.specializationlabel.setText(f"{doctor_title[1]}")  # Set Doctor's specialization
        else:
            self.titleLabel.setText("Welcome")
            self.specializationlabel.setText("")

    def return_to_homepage(self):
        """
        Closes the current doctor window and opens the HospitalHomePage.
        """
        # Create an instance of the HospitalHomePage
        self.homepage = HospitalHomePage()
        self.homepage.show()
        self.close()  # Close the current DoctorWindow

    def populate_doctor_details(self):
        """
        Fetches the details for a specific doctor and populates the UI elements with these details.
        """
        doctor_id = self.doctor_pk  # Assuming you have a way to get the current doctor's ID
        doctor_data = self.db.get_doctor_personal_records(doctor_id)
        
        if doctor_data:
            # Assuming the order of data returned is as follows:s
            # (DoctorID, Name, Specialization, Salary, HireDate, DepartmentName,
            #  TotalAppointments, AppointmentsThisMonth, TotalPatientsTreated, ThisMonthsSalary)
            self.DR_Name.setText(str(doctor_data[1]))  # Name
            self.DR_Specialization.setText(str(doctor_data[2]))  # Specialization
            self.DR_Salary.setText(f"{doctor_data[3]:,.2f}")  # Salary
            self.DR_Date.setText(doctor_data[4].strftime('%d/%m/%Y'))  # Hire Date formatted as DD/MM/YYYY
            #self.DR_Department.setText(str(doctor_data[5]))  # Department Name
            self.DR_TotalAppointments.setText(str(doctor_data[6]))  # Total Appointments
            self.DR_Appointment_thismonth.setText(str(doctor_data[7]))  # Appointments This Month
            self.DR_Total_Patients_treated.setText(str(doctor_data[8]))  # Total Patients Treated
            self.DR_ConsultationFee.setText(f"{doctor_data[9]:,.2f}")  # This Month's Salary (Sum of Consultation Fees)
        else:
            print("Failed to fetch doctor details or doctor does not exist.")

class AdminWindow(QtWidgets.QMainWindow):
    def __init__(self, db):
        super(AdminWindow, self).__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        # Load the Admin window UI
        uic.loadUi('Admin2.ui', self)  # Replace with the actual UI file
        self.setWindowTitle("Admin Dashboard")

        # page 1
        self.movetopatient.clicked.connect(self._initialize_page2)
        self.movetodoc.clicked.connect(self._initialize_page3)
        self.movetodept.clicked.connect(self._initialize_page5)
        self.movetostaff.clicked.connect(self._initialize_page4)
        #page 1 end

        # page 2
        self.patientback.clicked.connect(self._initialize_page1)
        self.patient_delete_btn.clicked.connect(lambda: self.delete_selected_row("Patient", "PatientID", self.patientTable))
        self.Goto_Update_Patient.clicked.connect(self._initialize_page6)
        #page 2 end

        # page 3
        self.doctorback.clicked.connect(self._initialize_page1)
        self.doctor_delete_btn.clicked.connect(lambda: self.delete_selected_row("Doctor", "DoctorID", self.doctorTable))
        self.Updatedocsalary.clicked.connect(self.updatesalary)
        self.Goto_Update_Doctor.clicked.connect(self._initialize_page7)
        
        #page 3 end

        # page 6
        self.Patient_Back_Button_3.clicked.connect(self._initialize_page1)
        self.update_patient_button_3.clicked.connect(self.UpdatePatient)
        # page 6 end

        # page 7
        self.Doctor_Back_Button.clicked.connect(self._initialize_page1)
        self.update_doctor_button.clicked.connect(self.UpdateDoctor)

        # page 7 end
        self._initialize_page1()

    def _initialize_page1(self):
        self.stackedWidget.setCurrentIndex(0)

        print("Initializing page 1...")

    def _initialize_page2(self):
        self.stackedWidget.setCurrentIndex(1)

        self._populate_patient_table()
        print("Initializing page 2...")

    def _initialize_page3(self):
        self.stackedWidget.setCurrentIndex(2)

        self._populate_doctor_table()
        print("Initializing page 3...")

    def _initialize_page4(self):
        self.stackedWidget.setCurrentIndex(3)
        self.staffback.clicked.connect(self._initialize_page1)
        self.staff_delete_btn.clicked.connect(lambda: self.delete_selected_row("Staff", "StaffID", self.staffTable))
        #self.Updatedocsalary.clicked.connect(self.updatesalary)
        self.addstafftodb.clicked.connect(self.add_staff)
        self._populate_staff_table()
        print("Initializing page 4...")

    def _initialize_page5(self):
        self.stackedWidget.setCurrentIndex(4)
        self.deptback.clicked.connect(self._initialize_page1)
        self.adddepttodb.clicked.connect(self.add_dept)
        self._populate_department_table()
        print("Initializing page 5...")

    def _initialize_page6(self):
        current_row = self.patientTable.currentRow()

        pk = self.patientTable.item(current_row, 0).text()
        self.Fetch_nd_populate_pat(pk)

        self.stackedWidget.setCurrentIndex(5)

    def _initialize_page7(self):
        current_row = self.doctorTable.currentRow()
        pk = self.doctorTable.item(current_row, 0).text()

        self.Fetch_nd_populate_doc(pk)
        self.stackedWidget.setCurrentIndex(6)

    def UpdateDoctor(self):
        # Gather data from input fields (example field names)
        name = self.d_firstName.text().strip() + self.d_middleName.text().strip() + self.d_lastName.text().strip()
        specialization = self.doctor_specialization_input.text().strip()
        contact_info = [
            self.doctor_contact_email_input.text().strip(),
            self.doctor_contact_phone_input.text().strip(),
            self.doctor_contact_address_input.text().strip(),
        ]
        department_id = self.doctor_department_input.text().strip()  # Assuming this is an ID or name
        schedule = None  # Schedule could be more complex
        username = self.doctor_username_input.text().strip()
        password = self.doctor_password_input.text().strip()
        consultationfees = self.doctor_consultationfee.text().strip()
        age = self.doctor_birthdate.date().daysTo(QDate.currentDate())

        # Simple validation checks
        if not all([name, specialization, contact_info, department_id]):
            self.show_error_message("Please fill all fields.")
            return

        # Debugging: Print out all the arguments to be passed to add_doctor
        print(f"name: {name}")
        print(f"specialization: {specialization}")
        print(f"contact_info: {contact_info}")
        print(f"age: {age}")
        print(f"department_id: {department_id}")
        print(f"consultationfees: {consultationfees}")
        print(f"username: {username}")
        print(f"password: {password}")


        current_row = self.doctorTable.currentRow()

        pk = self.doctorTable.item(current_row, 0).text()
        # Call the database method to add the doctor
        try:
            # Debugging: Print the arguments passed to the add_doctor method
            self.db.update_doctor(pk, name, specialization, contact_info[0], age, department_id, consultationfees)
            self.show_success_message("Doctor Updated successfully.")
        except Exception as e:
            self.show_error_message(f"Error updating doctor : {e}")

    def UpdatePatient(self):
        # Gather data from input fields (example field names)
        name = self.p_firstName_3.text().strip() + self.p_midName_3.text().strip() + self.p_lastName_3.text().strip()
        age = self.patient_age_input_3.text().strip()
        gender = self.patient_gender_input_3.text().strip()
        contact_info = [
            self.patient_contact_email_input_3.text().strip(),
            self.patient_contact_phone_input_3.text().strip(),
            self.patient_contact_address_input_3.text().strip(),
        ]
        address = self.patient_contact_address_input_3.text().strip()
        medical_record = None # self.patient_medical_record_input.text().strip()
        status = "Inactive" # self.patient_status_input.text().strip()
        username = self.patient_username_input_3.text().strip()
        password = self.patient_password_input_3.text().strip()

        # Simple validation checks
        if not all([name, age, gender, contact_info[1], address]):
            self.show_error_message("Please fill all fields.")
            return
        
        current_row = self.patientTable.currentRow()

        pk = self.patientTable.item(current_row, 0).text()
        # Call the database method to add the patient
        try:
            self.db.update_patient(pk, name, age, gender, contact_info[1], address, medical_record, None, username, password)
            self.show_success_message("Patient Updated successfully.")
        except Exception as e:
            self.show_error_message(f"Error updating patient: {e}")

    def Fetch_nd_populate_doc(self, doctor_id):
        """
        Fetches the doctor data from the database and populates the UI fields.
        
        :param doctor_id: The ID of the doctor whose details are to be fetched.
        """
        # Fetch doctor data from the database
        doctor_data = self.db.get_doctor_data(doctor_id)
        
        if doctor_data:
            # Split the full name into first, middle, and last names
            full_name = doctor_data[1].split()  # Assuming name is stored as "First Middle Last"
            if len(full_name) == 3:
                self.d_firstName.setText(full_name[0])
                self.d_middleName.setText(full_name[1])
                self.d_lastName.setText(full_name[2])
            elif len(full_name) == 2:
                self.d_firstName.setText(full_name[0])
                self.d_middleName.setText("")
                self.d_lastName.setText(full_name[1])
            else:
                self.d_firstName.setText(full_name[0])
                self.d_middleName.setText("")
                self.d_lastName.setText("")

            # Populate other fields
            self.doctor_specialization_input.setText(doctor_data[2])
            self.doctor_contact_email_input.setText(doctor_data[3])
            self.doctor_contact_phone_input.setText(doctor_data[4])
            self.doctor_contact_address_input.setText(doctor_data[5])
            self.doctor_birthdate.setDate(QDate.fromString(str(doctor_data[7]), "yyyy-MM-dd"))  # Assuming age is stored in birthdate
            self.doctor_consultationfee.setText(str(doctor_data[8]))
            self.doctor_department_input.setText(str(doctor_data[10]))  # Department ID

            # Optionally populate username and password if needed (from FKUserCredentialsID)
            # Assuming you have another function to fetch credentials if needed
            #self.doctor_username_input.setText(self.db.get_user_credentials(doctor_data[10])[0])  # Assuming you have a method to fetch username

        else:
            print(f"Doctor with ID {doctor_id} not found.")

    def Fetch_nd_populate_pat(self, patient_id):
        """
        Fetches the patient data from the database and populates the UI fields.
        
        :param patient_id: The ID of the patient whose details are to be fetched.
        """
        # Fetch patient data from the database
        patient_data = self.db.get_patient_data(patient_id)
        
        if patient_data:
            # Split the full name into first, middle, and last names
            full_name = patient_data[1].split()  # Assuming name is stored as "First Middle Last"
            if len(full_name) == 3:
                self.p_firstName_3.setText(full_name[0])
                self.p_midName_3.setText(full_name[1])
                self.p_lastName_3.setText(full_name[2])
            elif len(full_name) == 2:
                self.p_firstName_3.setText(full_name[0])
                self.p_midName_3.setText("")
                self.p_lastName_3.setText(full_name[1])
            else:
                self.p_firstName_3.setText(full_name[0])
                self.p_midName_3.setText("")
                self.p_lastName_3.setText("")

            # Populate other fields
            self.patient_age_input_3.setText(str(patient_data[2]))  # Age
            self.patient_gender_input_3.setText(patient_data[3])  # Gender
            self.patient_contact_email_input_3.setText("-")  # Contact email
            self.patient_contact_phone_input_3.setText(patient_data[4])  # Contact phone
            self.patient_contact_address_input_3.setText(patient_data[5])  # Contact address
            #self.patient_status_input_3.setText(patient_data[7])  # Patient status
            #self.patient_username_input.setText(self.db.get_user_credentials(patient_data[8])[0])  # Assuming you have a method to fetch username
            
        else:
            print(f"Patient with ID {patient_id} not found.")

    def _populate_patient_table(self):
        data = self.db.fetch_table_data("Patient")
        # Assuming the Patient table has columns: PatientID, Name, Age, Status
        important_columns = ["PatientID", "Name", "Age", "Status"]
        self._populate_table(self.patientTable, data, important_columns)

    def _populate_doctor_table(self):
        data = self.db.fetch_table_data("Doctor")
        # Assuming the Doctor table has columns: DoctorID, Name, Specialization, Salary
        important_columns = ["DoctorID", "Name", "Specialization", "Salary"]
        self._populate_table(self.doctorTable, data, important_columns)

    def _populate_staff_table(self):
        data = self.db.fetch_table_data("Staff")
        # Assuming the Staff table has columns: StaffID, Name, Role, ContactInfo
        important_columns = ["StaffID", "Name", "Role", "ContactInfo"]
        self._populate_table(self.staffTable, data, important_columns)

    def _populate_department_table(self):
        data = self.db.fetch_table_data("Department")
        # Assuming the Department table has columns: DepartmentID, DepartmentName, No_Rooms
        important_columns = ["DepartmentID", "DepartmentName", "No_Rooms"]
        self._populate_table(self.departmentTable, data, important_columns)

    def show_success_message(self, message):
        """
        Shows a success message in a message box.
        
        :param message: The message to display in the success box.
        """
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("Success")
        msg.setText(message)
        msg.exec()

    def show_error_message(self, message):
        """
        Shows an error message in a message box.
        
        :param message: The message to display in the error box.
        """
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.exec()
    #todo end
    def _populate_table(self, table_widget, data, columns):
        """
        Populates a QTableWidget with the given data and columns.
        :param table_widget: The QTableWidget instance.
        :param data: The data to populate.
        :param columns: The list of columns to include.
        """
        if not data:
            print(f"No data available for the selected table.")
            return

        # Extract column indices based on the specified columns
        all_columns = [desc[0] for desc in self.db.cursor.description]
        col_indices = [all_columns.index(col) for col in columns]

        # Populate the table widget
        table_widget.setRowCount(len(data))
        table_widget.setColumnCount(len(columns))
        table_widget.setHorizontalHeaderLabels(columns)

        for row_idx, row_data in enumerate(data):
            for col_idx, col_data in enumerate(col_indices):
                table_widget.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(row_data[col_data])))

    def delete_selected_row(self, table_name, primary_key, table_widget):
        """
        Deletes the selected row from the database and table widget.
        :param table_name: Name of the table in the database.
        :param primary_key: Primary key column of the table.
        :param table_widget: The QTableWidget containing the data.
        """
        current_row = table_widget.currentRow()
        if current_row == -1:
            QMessageBox.warning(self, "No Selection", "Please select a row to delete.")
            return

        # Fetch the primary key value from the selected row (assumes primary key is in column 0)
        primary_key_value = table_widget.item(current_row, 0).text()

        # Confirm deletion
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete the selected entry with {primary_key} = {primary_key_value}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            return

        # Call the database delete function
        if self.db.delete_entry(table_name, primary_key, primary_key_value):
            # Remove row from QTableWidget
            table_widget.removeRow(current_row)
            QMessageBox.information(self, "Success", f"Successfully deleted {primary_key} = {primary_key_value}.")
        else:
            QMessageBox.critical(self, "Error", f"Failed to delete  Error : Has an Appontment scheduled: {primary_key} = {primary_key_value}.")

    def updatesalary(self):
        doctor_id = self.doctorTable.item(self.doctorTable.currentRow(), 0).text()  # Assuming DoctorID is in the first column  # assuming doctor_id_input is the input field for doctor ID
        new_salary = self.new_salary_input.text()  # assuming new_salary_input is the input field for new salary
        
        if doctor_id and new_salary:
            if self.db.update_doctor_salary(doctor_id, new_salary):
                QMessageBox.information(self, "Success", "Doctor salary updated successfully.")
            else:
                QMessageBox.critical(self, "Error", "Failed to update doctor salary.")
        else:
            QMessageBox.warning(self, "Invalid Input", "Please enter both Doctor ID and New Salary.")

    def add_staff(self):
        name = self.staff_name_input.text()  # assuming staff_name_input is the input field for staff name
        role = self.staff_role_input.text()  # assuming staff_role_input is the input field for staff role
        contact_info = self.staff_contact_input.text()  # assuming staff_contact_input is the input field for staff contact info
        department_id = self.staff_dept_input.text()  # assuming staff_dept_input is the input field for staff department ID
        
        if name and role and contact_info and department_id:
            if self.db.add_staff_member(name, role, contact_info, department_id):
                QMessageBox.information(self, "Success", "Staff member added successfully.")
            else:
                QMessageBox.critical(self, "Error", "Failed to add staff member.")
        else:
            QMessageBox.warning(self, "Invalid Input", "Please fill all fields to add a staff member.")

    def add_dept(self):
        department_name = self.dept_name_input.text()  # assuming dept_name_input is the input field for department name
        no_rooms = self.dept_rooms_input.text()  # assuming dept_rooms_input is the input field for number of rooms
        dept_description = self.dept_desc_input.text()  # assuming dept_desc_input is the input field for department description
        
        if department_name and no_rooms and dept_description:
            if self.db.add_department(department_name, no_rooms, dept_description):
                QMessageBox.information(self, "Success", "Department added successfully.")
            else:
                QMessageBox.critical(self, "Error", "Failed to add department.")
        else:
            QMessageBox.warning(self, "Invalid Input", "Please fill all fields to add a department.")


class PatientWindow(QtWidgets.QMainWindow):
    def __init__(self, patient_pk,db):
        super(PatientWindow, self).__init__()
        self.db = db
        self.patient_pk = patient_pk
        self.init_ui()

    def init_ui(self):
        # Load the Patient window UI
        uic.loadUi('Patient.ui', self)  # Replace with the actual UI file
        self.setWindowTitle(f"Patient Dashboard - ID: {self.patient_pk}")
        self._initialize_page1()

        #page1
        self.Book_An_apt_btn.clicked.connect(self._initialize_page2)
        self.Logout_button.clicked.connect(self.return_to_homepage)
        self.GOTO_Billing.clicked.connect(self._initialize_page3)
        #page1 end

        #page2
        self.Doc_partial_name.textChanged.connect(self.populate_doctors_table)

        self.specialization_choice.currentIndexChanged.connect(self.populate_doctors_table)
        self.doctor_table_widget.itemSelectionChanged.connect(self.populate_appointments_table)
        self.appt_to_home.clicked.connect(self._initialize_page1)
        self.book_appointment_button.clicked.connect(self.bookappt)

        #page2 end

        #page3
        self.Back_frm_bill.clicked.connect(self._initialize_page1)
        self.PayBill.clicked.connect(self.pay_bill)
        self.BillingTable.itemSelectionChanged.connect(self.update_paybill_button)
        #page3 end
        print(f"Patient window initialized for Patient ID: {self.patient_pk}")

    def _initialize_page1(self):
        self.stackedWidget.setCurrentIndex(0)
        self.populate_patient_title()
        
        print("Initializing page 1...")

    def _initialize_page2(self):
        self.stackedWidget.setCurrentIndex(1)

        medical_specializations = [
            "General Practitioner", "Pediatrician", "Cardiologist", "Dermatologist", "Neurologist",
            "Orthopedic Surgeon", "Psychiatrist", "Oncologist", "Obstetrician", "Endocrinologist",
            "Ophthalmologist", "ENT Specialist", "Radiologist", "Anesthesiologist", "Urologist"
        ]
        self.specialization_choice.addItems(medical_specializations)

        print("Initializing page 2...")

    def _initialize_page3(self):
        self.stackedWidget.setCurrentIndex(2)
        self.populate_billing_table()

        print("Initializing page 3...")

    def populate_doctors_table(self):
        """
        Populates the QTableWidget with doctors based on the search criteria (partial name and specialization).
        This function uses the `search_doctors_by_specialization` function from the database.

        Fetches the values directly from the UI components:
        - partial_name: From the 'Doc_partial_name' QLineEdit
        - specialization: From the 'specialization_choice' QComboBox
        """
        # Fetch the input values from the UI components
        partial_name = self.Doc_partial_name.text()  # Get the text from the QLineEdit
        specialization = self.specialization_choice.currentText()  # Get the selected specialization from the QComboBox
        
        # Call the database function to get the search results
        doctor_data = self.db.search_doctors_by_specialization(partial_name, specialization)
        print(doctor_data)
        # Clear any existing data in the table
        self.doctor_table_widget.setRowCount(0)  # Clear the table
        
        # Check if results are found
        if doctor_data:
            # Set up the table with the correct number of rows
            self.doctor_table_widget.setRowCount(len(doctor_data))
            
            # Define column headers
            self.doctor_table_widget.setHorizontalHeaderLabels(["Doctor ID", "Doctor Name", "Specialization", "Consultation Fees"])

            # Populate the rows with data
            for row, doctor in enumerate(doctor_data):
                for col, data in enumerate(doctor):
                    item = QTableWidgetItem(str(data))  # Convert data to string if necessary
                    self.doctor_table_widget.setItem(row, col, item)
        else:
            # If no results, display a message (optional)
            self.doctor_table_widget.setRowCount(0)  # Clear the table if no results
            print("No doctors found for the given criteria.")

    def populate_appointments_table(self):
        """
        Populates the QTableWidget with unbooked appointments for a specific doctor.
        This function uses the `get_unbooked_appointments_by_doctor` function from the database.

        Fetches the doctor_id from the global scope (self.doctor_id).
        """
        # Fetch the doctor_id from the global scope
        doctor_id=self.doctor_table_widget.selectedItems()[0].text()
        
        # Call the database function to get the unbooked appointments for the doctor
        appointment_data = self.db.get_unbooked_appointments_by_doctor(doctor_id)
        
        # Clear any existing data in the table
        self.appointment_table_widget.setRowCount(0)  # Clear the table
        
        # Check if results are found
        if appointment_data:
            # Set up the table with the correct number of rows
            self.appointment_table_widget.setRowCount(len(appointment_data))
            
            # Define column headers
            self.appointment_table_widget.setHorizontalHeaderLabels(["Appointment ID", "Doctor Name", "Date", "Time"])

            # Populate the rows with data
            for row, appointment in enumerate(appointment_data):
                for col, data in enumerate(appointment):
                    item = QTableWidgetItem(str(data))  # Convert data to string if necessary
                    self.appointment_table_widget.setItem(row, col, item)
        else:
            # If no results, display a message (optional)
            self.appointment_table_widget.setRowCount(0)  # Clear the table if no results
            print("No unbooked appointments found for the given doctor.")

    def bookappt(self):
        """
        Books an appointment by calling the 'book_appointment' method from the db class.
        The appointment ID is taken from the selected appointment in the appointments table.
        The patient ID is the current patient's ID (self.patient_pk).
        """
        # Ensure an appointment is selected
        selected_items = self.appointment_table_widget.selectedItems()
        
        if selected_items:  # If at least one appointment is selected
            # Get the appointment ID from the selected row (assumes it's the first column)
            appointment_id = selected_items[0].text()

            # Call the db function to book the appointment
            self.db.book_appointment(self.patient_pk, appointment_id)

            # Optionally, provide feedback to the user (e.g., update UI, show message)
            print(f"Appointment {appointment_id} booked for patient {self.patient_pk}")
            self.populate_appointments_table()  # Refresh the appointment table after booking

        else:
            # If no appointment is selected, notify the user (optional)
            print("No appointment selected to book.")

    def populate_patient_title(self):
        """
        Populates the patient's title (name).
        
        :param patient_id: The ID of the patient.
        """
        patient_name = self.db.fetch_patient_title(self.patient_pk)
        
        if patient_name:
            self.titleLabel.setText(f"Welcome {patient_name}")  # Set Patient's name
        else:
            self.titleLabel.setText("Welcome")
    def return_to_homepage(self):
        """
        Closes the current patient window and opens the HospitalHomePage.
        """
        # Create an instance of the HospitalHomePage
        self.homepage = HospitalHomePage()
        self.homepage.show()
        self.close()  # Close the current PatientWindow

    def populate_billing_table(self):
        """
        Populates the BillingTable with all bills for the current patient.
        This function retrieves all bills using the `get_all_bills_for_patient` function from the db.
        """
        # Fetch the patient's bills using the provided patient ID
        billing_data = self.db.get_all_bills_for_patient(self.patient_pk)
        
        # Clear any existing data in the table before repopulating
        self.BillingTable.setRowCount(0)  # Clear the table
        
        # Check if results are found
        if billing_data:
            # Set up the table with the correct number of rows
            self.BillingTable.setRowCount(len(billing_data))
            
            # Define column headers
            self.BillingTable.setHorizontalHeaderLabels(["Invoice Number", "Service", "Fees", "Status"])

            # Populate the rows with data
            for row, bill in enumerate(billing_data):
                for col, data in enumerate(bill):
                    item = QTableWidgetItem(str(data))  # Convert data to string if necessary
                    self.BillingTable.setItem(row, col, item)
        else:
            # If no bills are found, display a message (optional)
            self.BillingTable.setRowCount(0)  # Clear the table if no results
            print(f"No bills found for patient ID {self.patient_pk}.")

    def update_paybill_button(self):
        """
        Enables or disables the 'PayBill' button based on the selected row's billing status.
        The button is enabled if the status is not 'Paid' and disabled if it is 'Paid'.
        """
        # Ensure a row is selected
        selected_items = self.BillingTable.selectedItems()
        
        if selected_items:  # Check if at least one row is selected
            # Get the status of the selected row (assumes it's in the last column)
            status = selected_items[-1].text()  # Assuming the status is in the last column
            
            # Enable the button if status is not "Paid", disable otherwise
            if status != "Paid":
                self.PayBill.setEnabled(True)  # Enable button
            else:
                self.PayBill.setEnabled(False)  # Disable button
        else:
            # If no row is selected, disable the button
            self.PayBill.setEnabled(False)

    def pay_bill(self):
        """
        Handles the payment process. When the 'PayBill' button is clicked, it updates the billing status to 'Paid'
        for the selected invoice number and shows a success message.
        """
        # Ensure a row is selected
        selected_items = self.BillingTable.selectedItems()
        
        if selected_items:  # If at least one row is selected
            # Get the invoice number of the selected row (assumes it's in the first column)
            invoice_number = int(selected_items[0].text())
            
            # Call the PayBill function from the database to update the status
            if self.db.PayBill(invoice_number):  # Assuming PayBill returns True on success
                # Update the status in the table
                for item in selected_items:
                    if item.column() == self.BillingTable.columnCount() - 1:  # Assuming status is in the last column
                        item.setText("Paid")  # Update the status to 'Paid'
                
                # Show success message
                QtWidgets.QMessageBox.information(self, "Success", f"Invoice {invoice_number} Payment Successful using Associated Card credentials.")
            else:
                # If PayBill fails, show an error message
                QtWidgets.QMessageBox.warning(self, "Error", "Failed to Pay.")
        else:
            QtWidgets.QMessageBox.warning(self, "Error", "No invoice selected.")


class HospitalHomePage(QtWidgets.QMainWindow):
    def __init__(self):
        super(HospitalHomePage, self).__init__()
        try:
            self.db = HospitalDatabase()
        except Exception as e:
            print(f"Error initializing database: {e}")
            sys.exit(1)
        # Load UI and initialize the stacked widget
        self.stacked_widget = QStackedWidget(self)  # Placeholder for actual stacked widget from UI
        self.init_ui()
        self.init_listeners()

    def init_ui(self):
        uic.loadUi('HomePage2.ui', self)
        print("UI initialized")
        self.backButton.clicked.connect(self._initialize_page1)
        pass  # Replace with actual UI initialization logic

    def init_listeners(self):
        self.Admin_button.clicked.connect(lambda: self._initialize_page4("Admin")) 
        self.Patient_button.clicked.connect(lambda: self._initialize_page4("Patient")) 
        self.Doctor_button.clicked.connect(lambda: self._initialize_page4("Doctor")) 
        
        
        # Assuming you have the relevant buttons for registration
        self.register_patient_button.clicked.connect(self.RegisterPatient)  # Patient registration button
        self.register_doctor_button.clicked.connect(self.RegisterDoctor)  # Doctor registration button
        self.Patient_Back_Button.clicked.connect(lambda: self._initialize_page4("Patient"))
        self.Doctor_Back_Button.clicked.connect(lambda: self._initialize_page4("Doctor"))

    def RegisterPatient(self):
        # Gather data from input fields (example field names)
        name = self.p_firstName.text().strip() + self.p_midName.text().strip() + self.p_lastName.text().strip()
        age = self.patient_age_input.text().strip()
        gender = self.patient_gender_input.text().strip()
        contact_info = [
            self.patient_contact_email_input.text().strip(),
            self.patient_contact_phone_input.text().strip(),
            self.patient_contact_address_input.text().strip(),
        ]
        address = self.patient_contact_address_input.text().strip()
        medical_record = None # self.patient_medical_record_input.text().strip()
        status = "Inactive" # self.patient_status_input.text().strip()
        username = self.patient_username_input.text().strip()
        password = self.patient_password_input.text().strip()

        # Simple validation checks
        if not all([name, age, gender, contact_info[1], address, status, username, password]):
            self.show_error_message("Please fill all fields.")
            return

        # Call the database method to add the patient
        try:
            self.db.add_patient(name, age, gender, contact_info[1], address, medical_record, status, username, password)
            self.show_success_message("Patient registered successfully.")
        except Exception as e:
            self.show_error_message(f"Error registering patient: {e}")

    def Authenticate_Doctor(self):
        try:
            # Assuming self.db is the instance of the database class
            username = self.username_input.text()  # Replace with your input widget
            password = self.password_input.text()  # Replace with your input widget
            
            # Authenticate doctor and get primary key
            doctor_pk = self.db.get_user_primary_key_via_authentication(username, password, isdoc=True)
            
            # Show success message
            self.show_success_message(f"Authentication successful! Doctor ID: {doctor_pk}")
            
            # Redirect to Doctor window
            print(f"attempting to create doc window with pk = {doctor_pk}")
            self.doctor_window = DoctorWindow(doctor_pk,self.db)
            print("window created")
            self.doctor_window.show()
            self.close()  # Close the current window
            return doctor_pk
        except Exception as e:
            # Show error message
            self.show_error_message(f"Authentication failed: {str(e)}")
            return None

    def Authenticate_Patient(self):
        try:
            # Assuming self.db is the instance of the database class
            username = self.username_input.text()  # Replace with your input widget
            password = self.password_input.text()  # Replace with your input widget
            
            # Authenticate patient and get primary key
            patient_pk = self.db.get_user_primary_key_via_authentication(username, password, isdoc=False)
            
            # Show success message
            self.show_success_message(f"Authentication successful! Patient ID: {patient_pk}")
            
            # Redirect to Patient window
            self.patient_window = PatientWindow(patient_pk,self.db)
            self.patient_window.show()
            self.close()  # Close the current window
            return patient_pk
        except Exception as e:
            # Show error message
            self.show_error_message(f"Authentication failed: {str(e)}")
            return None
        
    def Authenticate_Admin(self):
        # Assuming self.db is the instance of the database class
        username = self.username_input.text()  # Replace with your input widget
        password = self.password_input.text()  # Replace with your input widget
        
        # Authenticate patient and get primary key
        if(username == "admin" and password == "admin123" ):
            self.show_success_message(f"Authentication successful! Welcome Admin")
            self.admin_window = AdminWindow(self.db)
            self.admin_window.show()
            self.close()  # Close the current window

        else:
            self.show_error_message(f"Authentication failed: ")


    def RegisterDoctor(self):
        # Gather data from input fields (example field names)
        name = self.d_firstName.text().strip() + self.d_middleName.text().strip() + self.d_lastName.text().strip()
        specialization = self.doctor_specialization_input.text().strip()
        contact_info = [
            self.doctor_contact_email_input.text().strip(),
            self.doctor_contact_phone_input.text().strip(),
            self.doctor_contact_address_input.text().strip(),
        ]
        department_id = self.doctor_department_input.text().strip()  # Assuming this is an ID or name
        schedule = None  # Schedule could be more complex
        username = self.doctor_username_input.text().strip()
        password = self.doctor_password_input.text().strip()
        consultationfees = self.doctor_consultationfee.text().strip()
        age = self.doctor_birthdate.date().daysTo(QDate.currentDate())

        # Simple validation checks
        if not all([name, specialization, contact_info, department_id, username, password]):
            self.show_error_message("Please fill all fields.")
            return

        # Debugging: Print out all the arguments to be passed to add_doctor
        print(f"name: {name}")
        print(f"specialization: {specialization}")
        print(f"contact_info: {contact_info}")
        print(f"age: {age}")
        print(f"department_id: {department_id}")
        print(f"consultationfees: {consultationfees}")
        print(f"username: {username}")
        print(f"password: {password}")

        # Call the database method to add the doctor
        try:
            # Debugging: Print the arguments passed to the add_doctor method
            self.db.add_doctor(name, specialization, contact_info[0], age, department_id, consultationfees, username, password)
            self.show_success_message("Doctor registered successfully.")
        except Exception as e:
            self.show_error_message(f"Error registering doctor: {e}")


    def show_error_message(self, message):
        """Display an error message dialog."""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setText(message)
        msg.setWindowTitle("Error")
        msg.exec()

    def show_success_message(self, message):
        """Display a success message dialog."""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(message)
        msg.setWindowTitle("Success")
        msg.exec()

    def _initialize_page1(self):
        self.stackedWidget.setCurrentIndex(0)
        print("Initializing page 1...")

    def _initialize_page2(self):
        self.stackedWidget.setCurrentIndex(1)
        print("Initializing page 2...")

    def _initialize_page3(self):
        self.stackedWidget.setCurrentIndex(2)
        print("Initializing page 3...")

    def _initialize_page4(self, callername):
        self.stackedWidget.setCurrentIndex(3)
        #self.loginbackbtn.clicked.connect(self._initialize_page1)
        self.LoginHeader.setText(f"{callername} Login")
        if(callername == "Doctor"):
            try:
                self.registerButton.clicked.disconnect()
                self.user_LoginButton.clicked.disconnect()
            except:
                pass
            self.registerButton.clicked.connect(self._initialize_page3)
            self.user_LoginButton.clicked.connect(self.Authenticate_Doctor)
            pass
        elif(callername == "Patient"):
            try:
                self.registerButton.clicked.disconnect()
                self.user_LoginButton.clicked.disconnect()
            except:
                pass
            self.registerButton.clicked.connect(self._initialize_page2)
            self.user_LoginButton.clicked.connect(self.Authenticate_Patient)
            pass
        elif(callername == "Admin"):
            try:
                self.user_LoginButton.clicked.disconnect()
            except:
                pass
            self.user_LoginButton.clicked.connect(self.Authenticate_Admin)
            pass
        else:
            print("invalid USER")
            pass
        print("Initializing page 4...")

# Initialize and start the appl.icati
app = QApplication(sys.argv)
window = HospitalHomePage()
window.show()
sys.exit(app.exec())