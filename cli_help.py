def _fetch_local_db():
    """Fetch local database of CLI tools"""
    import os
    db_path = os.path.join(os.path.dirname(__file__), 'local_db.json')
    import json
    if os.path.exists(db_path):
        with open(db_path, 'r') as f:
            return json.load(f)
    return []


def list_tools():
    """List all discovered CLI tools"""
    try:
        tools = _fetch_local_db()
        return tools if tools else []
    except Exception:
        return []


def discover_cli_tools():
    """Discover and list available CLI tools"""
    return list_tools()


class CLIHelp:
    """CLI Help tool handler"""
    
    def __init__(self):
        self.tools = []
    
    def get_tools(self):
        """Get list of available tools"""
        return list_tools()
    
    def format_help(self, tool_name):
        """Format help information for a tool"""
        if tool_name:
            return f"Help for: {tool_name}"
        return self.get_tools()


if __name__ == '__main__':
    tools = list_tools()
    for tool in tools:
        print(tool)