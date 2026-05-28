from mcp.server.fastmcp import FastMCP
from azure.storage.filedatalake import DataLakeServiceClient
from azure.storage.filedatalake import DataLakeFileClient
from azure.storage.filedatalake import FileSystemClient
from azure.storage.filedatalake.aio import DataLakeDirectoryClient

from dataclasses import dataclass, field
from typing import List, Dict
import json



storage_account_name='mcpserverlearning'
storage_account_key='XXXXXXXXXXX' #ADLS Storage account key

account_url = f"https://{storage_account_name}.dfs.core.windows.net"

datalake_service_clent=DataLakeServiceClient(account_url=account_url, credential=storage_account_key)

mcp = FastMCP("ADLS2MCP")

@dataclass
class FilesystemListResponse:
    success: bool
    filesystems: List[str] = field(default_factory=list)
    error: str = ""

@dataclass
class CreateFilesystemResponse:
    name: str
    success: dict
    error: str = ""

@mcp.tool(
        name="list_filesystems",
        description="List all filesystems in the storage account"
    )
def list_filesystems() -> Dict[str, str]:
        """List all filesystems in the storage account.
        
        Returns:
            Dict containing the list of filesystems and operation status
        """
        try:
            fs = [container.name for container in datalake_service_clent.list_file_systems()]
            response = FilesystemListResponse(
                success=True,
                filesystems=fs,
                error=""
            )
            return json.dumps(response.__dict__)
        except Exception as e:
            return json.dumps(FilesystemListResponse(success=False, filesystems=[], error=str(e)).__dict__)

@mcp.tool(
        name="create_filesystem",
        description="Create a new ADLS2 filesystem (container)"
    )
def create_filesystem(name: str) -> Dict[str, str]:
    """Create a new filesystem in the storage account.
    
    Args:
        name: Name of the filesystem to create
        
    Returns:
        Dict containing the result of the operation
    """
    try:
        new_file_system=FileSystemClient(account_url=account_url, file_system_name=name, credential=storage_account_key)

        success = new_file_system.create_file_system()
        response = CreateFilesystemResponse(
            name=name,
            success="Created Successfully",
            error="" if success else "Failed to create filesystem"
        )
        return json.dumps(response.__dict__)
    
    except Exception as e:
         res=CreateFilesystemResponse(
            name=name,
            success=False,
            error="Failed to create filesystem" + str(e))
         return json.dumps(res.__dict__)
    
@mcp.tool(
        name="create_directory",
        description="Create a new directory in the ADLS2 filesystem (container)"
    )
async def create_directory(directory_name, file_system_name) -> str:
    '''
    Create a new directory under a File System or comtainer.

    Args:
        directory_name: Name of the Directory  to create.
        file_system_name : Name of the File System under which the directory needs to be created.
        
    Returns:
        Dict containing the result of the operation
    
    '''
    try:
        directory_client = DataLakeDirectoryClient(account_url=account_url, file_system_name=file_system_name, directory_name=directory_name, credential=storage_account_key)
        await directory_client.create_directory()
        return "Directory created successfully."
    except Exception as e:
        #print(f"Error creating directory: {e}")
        return f"Error creating directory: {e}"


@mcp.tool(
        name="upload_file",
        description="Upload a file to Filesystem Path"
    )
def upload_file(file_name: str,data: str, filesystemname: str) -> str:
    """Upload a file under filesystem path.
    
    Args:
        file_name: Name of the File to be uploaded
        data : Data to be written into the file
        filesystemname : Name of the filesystem
        
    Returns:
        String 
    """
    try:
        new_file_system=FileSystemClient(account_url=account_url, file_system_name=filesystemname, credential=storage_account_key)
        file_client = new_file_system.create_file(file_name)
        file_client.upload_data(data, overwrite=True)
        file_client.close()
        new_file_system.close()
        return "File written successfully"
    except Exception as e:
        return f"Error writing file: {e}"
    

@mcp.tool()
def rename_move_file(file_system_name: str, file_path : str,new_path : str):
    '''
    Rename or Move a file 
    
    Args:
        file_path: Path of the File to be renamed or moved
        new_path : New Path of the file
        file_system_name : Name of the filesystem
        
    Returns:
        String 
    
    
    '''
    try:
        datalake_file_client=DataLakeFileClient(account_url=account_url, file_system_name=file_system_name, file_path=file_path, credential=storage_account_key)
        datalake_file_client.rename_file(file_system_name +'/' +new_path)
        return "File moved or renamed successfully"
    except Exception as e:
        return f"Error moving or renaming file: {e}"