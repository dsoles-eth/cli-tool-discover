import os
import json

def _fetch_local_db():
    """Fetches the local database of tools."""
    db_path = os.path.join(os.path.dirname(__file__), 'tools_db.json')
    if not os.path.exists(db_path):
        return []
    with open(db_path, 'r') as f:
        return json.load(f)

def list_tools():
    """Lists all discovered tools."""
    try:
        tools = _fetch_local_db()
        return tools
    except Exception as e:
        print(f"Error fetching tools: {e}")
        return []

if __name__ == '__main__':
    tools = list_tools()
    for tool in tools:
        print(tool)
    print(f"Total tools: {len(tools)}")