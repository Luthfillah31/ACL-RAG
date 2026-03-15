import os
import json
import csv
import sqlite3

BASE_DIR = "data"
DOCUMENT_STORE_FILE = "document_store.json"

def crawl_chats():
    documents = []
    chat_file = os.path.join(BASE_DIR, "collaboration_tools", "chat_history.json")
    if os.path.exists(chat_file):
        with open(chat_file, 'r') as f:
            chat_data = json.load(f)
            for channel in chat_data:
                # Grouping messages by channel as a single searchable document
                content = "\n".join([f"{msg['user']} ({msg['timestamp']}): {msg['text']}" for msg in channel["messages"]])
                documents.append({
                    "doc_id": f"chat_{channel['channel']}",
                    "source_type": "collaboration_tool",
                    "content": content,
                    "metadata": {"channel": channel["channel"]},
                    "acls": channel["acls"]["allowed_groups"]
                })
    return documents

def crawl_issues():
    documents = []
    issue_file = os.path.join(BASE_DIR, "issue_tracking", "issues.csv")
    if os.path.exists(issue_file):
        with open(issue_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                content = f"Title: {row['title']}\nDescription: {row['description']}\nStatus: {row['status']}"
                documents.append({
                    "doc_id": f"issue_{row['issue_id']}",
                    "source_type": "issue_tracking",
                    "content": content,
                    "metadata": {"assignee": row["assignee"], "status": row["status"]},
                    "acls": [g.strip() for g in row["allowed_groups"].split(",")]
                })
    return documents

def crawl_databases():
    documents = []
    db_file = os.path.join(BASE_DIR, "databases", "employee_directory.db")
    if os.path.exists(db_file):
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, department, email, allowed_groups FROM employees")
        for row in cursor.fetchall():
            content = f"Employee Name: {row[1]}\nDepartment: {row[2]}\nEmail: {row[3]}"
            documents.append({
                "doc_id": f"db_emp_{row[0]}",
                "source_type": "database",
                "content": content,
                "metadata": {"department": row[2]},
                "acls": [g.strip() for g in row[4].split(",")]
            })
        conn.close()
    return documents

def crawl_electronic_files():
    documents = []
    files_dir = os.path.join(BASE_DIR, "electronic_files")
    for root, _, files in os.walk(files_dir):
        for file in files:
            if file.endswith(".meta.json"):
                continue # Skip metadata files during main loop, process them alongside their content files
            
            file_path = os.path.join(root, file)
            meta_path = file_path + ".meta.json"
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Default ACLs if no meta file exists
            acls = ["Admin"] 
            metadata = {}
            if os.path.exists(meta_path):
                with open(meta_path, 'r') as mf:
                    meta_data = json.load(mf)
                    acls = meta_data.get("acls", {}).get("allowed_groups", ["Admin"])
                    metadata["author"] = meta_data.get("author", "unknown")

            documents.append({
                "doc_id": f"file_{file}",
                "source_type": "electronic_file",
                "content": content,
                "metadata": metadata,
                "acls": acls
            })
    return documents

if __name__ == "__main__":
    print("Starting Crawler Pipeline...")
    all_documents = []
    all_documents.extend(crawl_chats())
    all_documents.extend(crawl_issues())
    all_documents.extend(crawl_databases())
    all_documents.extend(crawl_electronic_files())
    
    # Save the unified data to our mock Document Store
    with open(DOCUMENT_STORE_FILE, 'w') as f:
        json.dump(all_documents, f, indent=4)
        
    print(f"Crawler finished. Ingested {len(all_documents)} documents into {DOCUMENT_STORE_FILE}.")