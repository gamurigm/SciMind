import json
from pathlib import Path

def list_sessions():
    backup_file = Path("data/sessions_backup.json")
    if not backup_file.exists():
        print("No sessions backup file found.")
        return

    with open(backup_file, "r", encoding="utf-8") as f:
        try:
            sessions = json.load(f)
        except json.JSONDecodeError:
            print("Error decoding JSON.")
            return

    print(f"Found {len(sessions)} sessions.")
    for sid, data in sessions.items():
        topic = data.get("protocol", {}).get("research_topic", "N/A")
        papers = data.get("papers", [])
        step = data.get("step", "N/A")
        print(f"Session ID: {sid}")
        print(f"  Topic: {topic}")
        print(f"  Step: {step}")
        print(f"  Papers Count: {len(papers)}")
        print("-" * 30)

if __name__ == "__main__":
    list_sessions()
