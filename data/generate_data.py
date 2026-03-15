import os
import json
import csv
import sqlite3
from datetime import datetime, timedelta

BASE_DIR = "mock_data_sources"

def setup_directories():
    directories = [
        "collaboration_tools",
        "issue_tracking",
        "databases",
        "electronic_files/engineering",
        "electronic_files/hr"
    ]
    for d in directories:
        os.makedirs(os.path.join(BASE_DIR, d), exist_ok=True)

def generate_chat_data():
    # Mocks persistent chat channels (e.g., Slack/Teams)
    chat_file = os.path.join(BASE_DIR, "collaboration_tools", "chat_history.json")
    chat_data = [
        {
            "channel": "engineering-general",
            "messages": [
                {"user": "alice_eng", "timestamp": "2023-10-01T10:00:00Z", "text": "Did anyone deploy the new search indexing pipeline?"},
                {"user": "bob_eng", "timestamp": "2023-10-01T10:05:00Z", "text": "Yes, it's live. Latency is looking good under the 1-second threshold."}
            ],
            "acls": {"allowed_groups": ["Engineering", "Admin"]}
        },
        {
            "channel": "hr-announcements",
            "messages": [
                {"user": "charlie_hr", "timestamp": "2023-10-02T09:00:00Z", "text": "Reminder: Open enrollment for benefits starts next week."}
            ],
            "acls": {"allowed_groups": ["All_Employees"]}
        }
    ]
    with open(chat_file, 'w') as f:
        json.dump(chat_data, f, indent=4)

def generate_issue_tracking_data():
    # Mocks Jira/GitHub issues
    issue_file = os.path.join(BASE_DIR, "issue_tracking", "issues.csv")
    issues = [
        {"issue_id": "ENG-101", "title": "Fix memory leak in Crawler", "description": "The file connector is not closing file handlers.", "status": "In Progress", "assignee": "alice_eng", "allowed_groups": "Engineering"},
        {"issue_id": "ENG-102", "title": "Update UI for Search Bar", "description": "Add autocomplete suggestions to the main search bar.", "status": "Done", "assignee": "bob_eng", "allowed_groups": "Engineering,Product"},
        {"issue_id": "HR-201", "title": "Onboard new hire: David", "description": "Setup laptop and accounts for David starting Nov 1.", "status": "Open", "assignee": "charlie_hr", "allowed_groups": "HR,IT"}
    ]
    with open(issue_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["issue_id", "title", "description", "status", "assignee", "allowed_groups"])
        writer.writeheader()
        writer.writerows(issues)

def generate_database_data():
    # Mocks a relational database
    db_file = os.path.join(BASE_DIR, "databases", "employee_directory.db")
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS employees 
                      (id INTEGER PRIMARY KEY, name TEXT, department TEXT, email TEXT, allowed_groups TEXT)''')
    cursor.execute("DELETE FROM employees") # Clear old data
    
    employees = [
        (1, "Alice Smith", "Engineering", "alice@company.com", "Admin,HR"),
        (2, "Bob Jones", "Engineering", "bob@company.com", "Admin,HR"),
        (3, "Charlie Davis", "HR", "charlie@company.com", "Admin,HR")
    ]
    cursor.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?)", employees)
    conn.commit()
    conn.close()

def generate_electronic_files():
    # Mocks file storage with sidecar metadata files for ACLs
    eng_dir = os.path.join(BASE_DIR, "electronic_files", "engineering")
    hr_dir = os.path.join(BASE_DIR, "electronic_files", "hr")

    # File 1: Python Script
    with open(os.path.join(eng_dir, "search_algorithm.py"), 'w') as f:
        f.write("def perform_search(query):\n    return 'Results for ' + query\n")
    with open(os.path.join(eng_dir, "search_algorithm.py.meta.json"), 'w') as f:
        json.dump({"acls": {"allowed_groups": ["Engineering"]}, "author": "alice_eng"}, f)

    # File 2: Markdown Wiki
    with open(os.path.join(eng_dir, "architecture_doc.md"), 'w') as f:
        f.write("# System Architecture\nThe system uses a generative AI model to summarize search results if latency is under 2 seconds.\n")
    with open(os.path.join(eng_dir, "architecture_doc.md.meta.json"), 'w') as f:
        json.dump({"acls": {"allowed_groups": ["Engineering", "Product"]}, "author": "bob_eng"}, f)

    # File 3: HR Text Document
    with open(os.path.join(hr_dir, "company_holidays_2024.txt"), 'w') as f:
        f.write("Company Holidays 2024:\n- Jan 1: New Year\n- Dec 25: Christmas\n")
    with open(os.path.join(hr_dir, "company_holidays_2024.txt.meta.json"), 'w') as f:
        json.dump({"acls": {"allowed_groups": ["All_Employees"]}, "author": "charlie_hr"}, f)

if __name__ == "__main__":
    print("Generating mock enterprise data...")
    setup_directories()
    generate_chat_data()
    generate_issue_tracking_data()
    generate_database_data()
    generate_electronic_files()
    print(f"Data successfully generated in ./{BASE_DIR}/")