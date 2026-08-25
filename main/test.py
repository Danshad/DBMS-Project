from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QGroupBox, QLabel, QLineEdit, QPushButton, QHBoxLayout, QWidget, QMessageBox
)
from PyQt6.QtCore import Qt
import sys


# Mock Database Handler
class MockDatabaseHandler:
    """
    Mock implementation of a database handler for testing purposes.
    """

    def __init__(self):
        # Simulate tables and data
        self.data = {
            "Patient": [
                (1, "John Doe", 30, "Male"),
                (2, "Jane Smith", 25, "Female"),
            ],
            "Doctor": [
                (1, "Dr. Alice", "Cardiology", 500),
                (2, "Dr. Bob", "Neurology", 750),
            ],
            "Staff": [
                (1, "Sam", "Nurse"),
                (2, "Lucy", "Technician"),
            ],
            "Department": [
                (1, "Radiology", 10),
                (2, "Emergency", 20),
            ],
        }

    def fetch_table_data(self, table_name):
        """
        Fetches data for the specified table.
        """
        return self.data.get(table_name, [])

    def update_table_entry(self, table_name, primary_key_col, primary_key, update_data):
        """
        Updates a mock table entry. For simplicity, this just logs the update operation.
        """
        print(f"Updating {table_name}: {primary_key_col}={primary_key}, Data={update_data}")

    def insert_into_table(self, table_name, new_data):
        """
        Adds a new entry to the mock table.
        """
        print(f"Inserting into {table_name}: Data={new_data}")


# Main UI Class
class AdminUI(QMainWindow):
    def __init__(self, db_handler):
        super().__init__()
        self.db = db_handler  # Instance of MockDatabaseHandler
        self.current_table = None  # Currently displayed table

        # Set up the window
        self.setWindowTitle("Admin Dashboard")
        self.setGeometry(100, 100, 1000, 600)

        # Main layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        # Table Widget
        self.table_widget = QTableWidget()
        self.table_widget.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_widget.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table_widget.itemSelectionChanged.connect(self.handle_row_selection)
        self.main_layout.addWidget(self.table_widget)

        # Details Panel
        self.details_group = QGroupBox("Details")
        self.details_layout = QVBoxLayout(self.details_group)
        self.main_layout.addWidget(self.details_group)

        # Form Fields for Details Panel
        self.fields = {}
        self.form_layout = QVBoxLayout()
        self.details_layout.addLayout(self.form_layout)

        # Save Button
        self.save_button = QPushButton("Save Changes")
        self.save_button.clicked.connect(self.save_changes)
        self.details_layout.addWidget(self.save_button)

        # Add New Entry Button
        self.add_button = QPushButton("Add New Entry")
        self.add_button.clicked.connect(self.add_new_entry)
        self.details_layout.addWidget(self.add_button)

    def load_table(self, table_name):
        """
        Loads the given table into the table widget and sets up relevant fields for details.
        :param table_name: The name of the table to display.
        """
        self.current_table = table_name
        data = self.db.fetch_table_data(table_name)

        if not data:
            QMessageBox.warning(self, "Error", f"No data found in table {table_name}.")
            return

        # Clear the table widget
        self.table_widget.clear()
        self.table_widget.setRowCount(0)

        # Define relevant columns for each table
        relevant_columns = {
            "Patient": ["PatientID", "Name", "Age", "Gender"],
            "Doctor": ["DoctorID", "Name", "Specialization", "ConsultationFees"],
            "Staff": ["StaffID", "Name", "Role"],
            "Department": ["DepartmentID", "DepartmentName", "No_Rooms"]
        }

        headers = relevant_columns.get(table_name, [])
        self.table_widget.setColumnCount(len(headers))
        self.table_widget.setHorizontalHeaderLabels(headers)

        # Populate the table with data
        for row_data in data:
            self.add_table_row(row_data, headers)

        # Prepare the details form
        self.setup_details_form(headers)

    def add_table_row(self, row_data, headers):
        """
        Adds a row of data to the table widget.
        """
        row_index = self.table_widget.rowCount()
        self.table_widget.insertRow(row_index)

        for col_index, _ in enumerate(headers):
            value = row_data[col_index]
            self.table_widget.setItem(row_index, col_index, QTableWidgetItem(str(value)))

    def setup_details_form(self, headers):
        """
        Sets up the details form with fields corresponding to the table's columns.
        """
        # Clear previous form fields
        for field in self.fields.values():
            field.deleteLater()
        self.fields.clear()

        # Create new fields
        for header in headers:
            label = QLabel(header)
            field = QLineEdit()
            self.fields[header] = field

            self.form_layout.addWidget(label)
            self.form_layout.addWidget(field)

    def handle_row_selection(self):
        """
        Handles the selection of a row in the table and populates the details form.
        """
        selected_items = self.table_widget.selectedItems()
        if not selected_items:
            return

        # Get the primary key of the selected row
        primary_key = selected_items[0].text()

        # Populate the details form
        for col_index, header in enumerate(self.fields.keys()):
            self.fields[header].setText(selected_items[col_index].text())

    def save_changes(self):
        """
        Saves changes made to the selected entry in the details form.
        """
        if not self.current_table:
            QMessageBox.warning(self, "Error", "No table is currently loaded.")
            return

        # Gather updated data
        update_data = {column: field.text() for column, field in self.fields.items()}
        primary_column = list(self.fields.keys())[0]
        primary_value = update_data.pop(primary_column)

        self.db.update_table_entry(self.current_table, primary_column, primary_value, update_data)
        self.load_table(self.current_table)  # Refresh table data

    def add_new_entry(self):
        """
        Adds a new entry to the current table based on the details form.
        """
        if not self.current_table:
            QMessageBox.warning(self, "Error", "No table is currently loaded.")
            return

        # Gather data from the form
        new_data = tuple(field.text() for field in self.fields.values())

        self.db.insert_into_table(self.current_table, new_data)
        self.load_table(self.current_table)  # Refresh table data


# Entry point
if __name__ == "__main__":
    app = QApplication(sys.argv)
    db_handler = MockDatabaseHandler()

    admin_ui = AdminUI(db_handler)
    admin_ui.load_table("Patient")  # Load initial table
    admin_ui.show()

    sys.exit(app.exec())
