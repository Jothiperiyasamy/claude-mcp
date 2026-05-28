# ADLS2 MCP Server

A Model Context Protocol (MCP) server that exposes Azure Data Lake Storage Gen2 (ADLS2) operations as tools for Claude and other MCP-compatible AI clients.

---

## Prerequisites

Before running the server, make sure you have the following installed:

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10+ | [python.org](https://www.python.org/downloads/) |
| `uv` | Latest | Package/script runner — see install below |
| Azure ADLS2 account | — | Storage account with Data Lake Gen2 enabled |

### Install `uv`

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

After installing, restart your terminal and verify:

```powershell
uv --version
```

---

## Setup

### 1. Clone / Copy the server

Place `adls_mcp_server.py` in a folder you control, for example:

```
C:\Users\<you>\MyMCPServer\adls_mcp_server.py
```

### 2. Configure your Azure credentials

Open `adls_mcp_server.py` and update lines 13–14 with your real values:

```python
storage_account_name = 'your_storage_account_name'   # e.g. 'mcpserverlearning'
storage_account_key  = 'your_storage_account_key'    # Primary or secondary key from Azure Portal
```

**Where to find these in Azure Portal:**
1. Go to your Storage Account → **Security + networking** → **Access keys**
2. Copy **Storage account name** and either **key1** or **key2**

> **Security tip:** Avoid committing the key to source control. Consider loading it from an environment variable:
> ```python
> import os
> storage_account_key = os.environ["ADLS_STORAGE_KEY"]
> ```

---

## Running the Server Manually

Run the server directly with `uv` (it auto-installs dependencies):

```powershell
uv run --with "mcp[cli]" mcp run "C:\Users\<you>\MyMCPServer\adls_mcp_server.py"
```

You should see output confirming the MCP server has started. Keep this terminal open while Claude Desktop or Claude Code is connecting.

---

## Integrating with Claude Desktop

### 1. Locate the config file

Claude Desktop config lives at:

```
%APPDATA%\Claude\claude_desktop_config.json
```

Open it (create if it doesn't exist) and add the `mcpServers` block:

```json
{
  "mcpServers": {
    "ADLS2MCP": {
      "command": "uv.EXE",
      "args": [
        "run",
        "--with",
        "mcp[cli]",
        "mcp",
        "run",
        "C:\\Users\\<you>\\MyMCPServer\\adls_mcp_server.py"
      ]
    }
  }
}
```

> Replace the path with the **absolute path** to your `adls_mcp_server.py`. Use double backslashes `\\` in JSON.

### 2. Restart Claude Desktop

After saving the config, fully quit and reopen Claude Desktop. The **ADLS2MCP** server will appear in the tools panel.

---

## Integrating with Claude Code (CLI)

Add the MCP server to Claude Code's global settings so it is available in every project:

```powershell
claude mcp add ADLS2MCP uv.EXE -- run --with "mcp[cli]" mcp run "C:\Users\<you>\MyMCPServer\adls_mcp_server.py"
```

Verify it was registered:

```powershell
claude mcp list
```

---

## Available Tools

Once the server is running, Claude can call the following tools:

### `list_filesystems`
List all filesystems (containers) in the storage account.

- **Args:** none
- **Returns:** JSON with `success`, `filesystems` (list of names), `error`

**Example prompt:**
> "List all filesystems in my ADLS2 account."

---

### `create_filesystem`
Create a new filesystem (container) in the storage account.

- **Args:**
  - `name` (string) — name of the new filesystem
- **Returns:** JSON with `name`, `success`, `error`

**Example prompt:**
> "Create a new filesystem called `raw-data`."

---

### `create_directory`
Create a directory inside an existing filesystem.

- **Args:**
  - `directory_name` (string) — directory path to create
  - `file_system_name` (string) — filesystem that will contain the directory
- **Returns:** Success or error string

**Example prompt:**
> "Create a directory named `2024/logs` inside the `raw-data` filesystem."

---

### `upload_file`
Upload (or overwrite) a file with text content into a filesystem.

- **Args:**
  - `file_name` (string) — target path/filename inside the filesystem
  - `data` (string) — content to write into the file
  - `filesystemname` (string) — destination filesystem
- **Returns:** Success or error string

**Example prompt:**
> "Upload a file called `hello.txt` with content `Hello World` to the `raw-data` filesystem."

---

### `rename_move_file`
Rename or move a file within a filesystem.

- **Args:**
  - `file_system_name` (string) — filesystem containing the file
  - `file_path` (string) — current path of the file
  - `new_path` (string) — new path/name for the file
- **Returns:** Success or error string

**Example prompt:**
> "Move `hello.txt` to `archive/hello.txt` in the `raw-data` filesystem."

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `uv: command not found` | `uv` not installed or not on PATH | Reinstall `uv`, restart terminal |
| `AuthenticationFailed` from Azure | Wrong storage key | Double-check key in Azure Portal |
| Tools not visible in Claude | Config path wrong or server not started | Use absolute path, check JSON syntax |
| `ModuleNotFoundError: mcp` | Dependencies not installed | `uv` handles this automatically — ensure `--with mcp[cli]` is in args |
| `create_directory` fails | Filesystem doesn't exist yet | Create the filesystem first with `create_filesystem` |

---

## Dependencies

These are automatically resolved by `uv` at runtime — no manual `pip install` needed:

- `mcp[cli]` — MCP framework (FastMCP)
- `azure-storage-file-datalake` — Azure ADLS2 SDK

---

## Project Structure

```
MyMCPServer/
├── adls_mcp_server.py        # MCP server — tools and Azure client
├── claude_desktop_config.json # Sample Claude Desktop config (update path)
└── README.md                 # This file
```
