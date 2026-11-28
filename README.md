# FraudGuard – Transaction Fraud Detection

FraudGuard is a web-based fraud detection application that allows users to upload transaction records in CSV or Excel format and analyze them to identify potentially suspicious transactions.

## Features

- Upload CSV and Excel transaction files.
- Analyze transaction records using binary classification.
- Identify potentially suspicious transactions.
- Display analysis results through a web interface.

## Technologies Used

- Python
- Flask
- HTML, CSS and JavaScript
- Pandas
- Binary Classification

## Project Structure

FraudGuard/
├── app.py
├── advanced_fraud_detector.py
├── db_config.py
├── static/
├── templates/
├── requirements.txt
├── .gitignore
└── README.md

## Installation

1. Clone the repository.

   git clone https://github.com/your-username/FraudGuard.git

2. Open the project folder.

   cd FraudGuard

3. Create a Python virtual environment.

   python -m venv venv

4. Activate the environment on Windows.

   venv\Scripts\activate

5. Install the dependencies.

   pip install -r requirements.txt

6. Run the application.

   python app.py

7. Open the local URL displayed in the terminal.

## Usage

1. Open the application in your browser.
2. Upload a supported CSV or Excel transaction file.
3. Run the analysis.
4. Review the identified suspicious transaction records.

## Disclaimer

FraudGuard is an academic project. Its classification results are intended for educational analysis and should not be treated as confirmed evidence of fraud.

## Author

Developed as an academic project by Riddhi Pawar.
