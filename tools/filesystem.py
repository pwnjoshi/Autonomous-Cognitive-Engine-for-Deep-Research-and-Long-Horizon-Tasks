def ls(state):
    """List filenames currently stored in the virtual state file system."""
    return list(state["files"].keys())


def write_file(state, filename: str, content: str):
    """Create or replace an in-memory file entry."""
    state["files"][filename] = content
    return f"File '{filename}' written successfully."


def read_file(state, filename: str):
    """Retrieve an in-memory file, or report that it does not exist."""
    if filename not in state["files"]:
        return "File not found."
    return state["files"][filename]


def edit_file(state, filename: str, new_content: str):
    """Update an existing virtual file."""
    if filename not in state["files"]:
        return "File not found."
    state["files"][filename] = new_content
    return f"File '{filename}' updated successfully."
