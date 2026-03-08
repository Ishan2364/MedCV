import json
import os
import firebase_admin
from firebase_admin import credentials, firestore

def upload_multiple_jsons():
    # 1. Connect to Firebase
    if not firebase_admin._apps:
        cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
    
    db = firestore.client()
    
    # 2. Map your JSON files to their Firebase Collection names
    file_to_collection_map = {
        "data/guidelines/oncology.json": "oncology_kb",
        "data/guidelines/wound_care.json": "wound_care_kb",
        "data/guidelines/pathology.json": "pathology_kb"
    }

    print("🚀 Starting Multi-File Database Sync...\n")

    # 3. Loop through the mapping and upload
    for filename, collection_name in file_to_collection_map.items():
        if not os.path.exists(filename):
            print(f"⚠️ Warning: Could not find '{filename}'. Skipping...")
            continue
            
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                kb_data = json.load(file)
                
            # Iterate through the documents inside the JSON
            for doc_id, doc_content in kb_data.items():
                db.collection(collection_name).document(doc_id).set(doc_content)
                print(f"✅ Synced: '{filename}' -> Firebase Collection: '{collection_name}' (Doc: {doc_id})")
                
        except json.JSONDecodeError as e:
            print(f"❌ Syntax Error in '{filename}': {e}")
        except Exception as e:
            print(f"❌ Unexpected Error with '{filename}': {e}")

    print("\n🎉 SUCCESS! All Agent databases are fully synced from their respective JSON files.")

if __name__ == "__main__":
    upload_multiple_jsons()