
from os import name

from tomlkit import value

from tools.app_tools import (
    list_available_apps,
    get_app_status,
    open_application,
    open_workspace
)

from tools.file_write_tools import (
    get_workspace_info,
    create_directory,
    create_text_file,
    append_text_file,
    rename_file
)

from core.permissions import (
    PermissionLevel,
    PermissionManager
)

from tools.system_tools import (
    get_current_datetime,
    get_system_info,
    get_cpu_info,
    get_cpu_usage,
    get_memory_info,
    get_disk_info,
    get_computer_name,
    get_top_processes,
    get_system_uptime,
    get_battery_info,
    get_gpu_info
)

from tools.file_tools import (
    get_home_directory,
    list_directory,
    search_files,
    get_file_info,
    read_text_file,
    get_available_drives
)


class ToolRegistry:

    def __init__(self):

        self.tools = {}
        self.permissions = PermissionManager()

    def register(
        self,
        name,
        description,
        function,
        permission,
        properties=None,
        required=None
    ):

        if properties is None:
            properties = {}

        if required is None:
            required = []

        self.tools[name] = {
            "function": function,
            "permission": permission,
            "schema": {
                "type": "function",
                "function": {
                    "name": name,
                    "description": description,
                    "parameters": {
                        "type": "object",
                        "properties": properties,
                        "required": required,
                        "additionalProperties": False
                    }
                }
            }
        }

    def get_schemas(self):

        return [
            tool["schema"]
            for tool in self.tools.values()
        ]

    def validate_arguments(
        self,
        tool,
        arguments
    ):

        parameters = tool["schema"][
            "function"
        ]["parameters"]

        properties = parameters["properties"]

        required = parameters["required"]

        for name in required:

            if name not in arguments:

                return (
                    f"Missing required argument: {name}"
                )

        for name, value in arguments.items():

            if name not in properties:

                return (
                    f"Unexpected argument: {name}"
                )

            expected = properties[name]["type"]

            if expected != "string":

                return "Unsupported argument type"

            if not isinstance(value, str):

                return (
                    f"Argument {name} must be a string"
                )

            if not value.strip():

                return (
                    f"Argument {name} cannot be empty"
                )

            max_length = (
                32768 if name == "content" else 4096
)

        if len(value) > max_length:

            return (
                 f"Argument {name} is too long"
    )

            if "\x00" in value:

                return (
                    f"Invalid characters in {name}"
                )

        return None

    def execute(self, name, arguments=None):

        if not isinstance(name, str):

            return {
                "error": "Invalid tool name"
            }

        if arguments is None:

            arguments = {}

        if name not in self.tools:

            return {
                "error": "Unknown tool"
            }

        if not isinstance(arguments, dict):

            return {
                "error": "Invalid arguments"
            }

        tool = self.tools[name]

        validation_error = self.validate_arguments(
            tool,
            arguments
        )

        if validation_error:

            return {
                "error": validation_error
            }

        authorized = self.permissions.authorize(
            name,
            tool["permission"],
            arguments
        )

        if not authorized:

            return {
                "error": "Permission denied"
            }

        try:

            print(f"[EXECUTING] {name}")

            result = tool["function"](
                **arguments
            )

            print(f"[COMPLETED] {name}")

            return result

        except Exception as error:

            return {
                "error": str(error)
            }


def create_registry():

    registry = ToolRegistry()

    read_only = PermissionLevel.READ_ONLY

    # System tools

    system_definitions = [

        (
            get_current_datetime,
            "Get actual current local date, time "
            "and timezone from the Windows clock. "
            "Always use for current time questions."
        ),

        (
            get_system_info,
            "Get operating system and architecture."
        ),

        (
            get_cpu_info,
            "Get processor and core information."
        ),

        (
            get_cpu_usage,
            "Measure current CPU utilization."
        ),

        (
            get_memory_info,
            "Get current RAM usage and availability."
        ),

        (
            get_disk_info,
            "Get total and available disk storage."
        ),

        (
            get_computer_name,
            "Get the local computer hostname."
        ),

        (
            get_top_processes,
            "Get ten processes consuming most RAM."
        ),

        (
            get_system_uptime,
            "Get time since operating system boot."
        ),

        (
            get_battery_info,
            "Get battery and charging information."
        ),

        (
            get_gpu_info,
            "Get graphics adapters and drivers."
        )

    ]

    for function, description in system_definitions:

        registry.register(
            name=function.__name__,
            description=description,
            function=function,
            permission=read_only
        )

    # File tools without arguments

    registry.register(
        name="get_home_directory",
        description=(
            "Get the user's home directory and "
            "authorized filesystem directories."
        ),
        function=get_home_directory,
        permission=read_only
    )

    registry.register(
        name="get_available_drives",
        description=(
            "List available storage drive metadata."
        ),
        function=get_available_drives,
        permission=read_only
    )

    # Shared path parameter

    path_property = {
        "type": "string",
        "description": (
            "Absolute authorized filesystem path "
            "or path starting with ~/."
        )
    }

    # File tools with arguments

    registry.register(
        name="list_directory",
        description=(
            "List files and folders inside "
            "an authorized directory."
        ),
        function=list_directory,
        permission=read_only,
        properties={
            "path": path_property
        },
        required=["path"]
    )

    registry.register(
        name="search_files",
        description=(
            "Recursively search an authorized "
            "directory by filename or wildcard."
        ),
        function=search_files,
        permission=read_only,
        properties={
            "path": path_property,
            "pattern": {
                "type": "string",
                "description": (
                    "Filename pattern such as "
                    "*.pdf, *.py or *report*."
                )
            }
        },
        required=["path", "pattern"]
    )

    registry.register(
        name="get_file_info",
        description=(
            "Get filename, size, modification "
            "date and extension."
        ),
        function=get_file_info,
        permission=read_only,
        properties={
            "path": path_property
        },
        required=["path"]
    )

    registry.register(
        name="read_text_file",
        description=(
            "Read supported text and source code "
            "files inside authorized directories."
        ),
        function=read_text_file,
        permission=read_only,
        properties={
            "path": path_property
        },
        required=["path"]
    )


    # Workspace and write tools

    write = PermissionLevel.WRITE

    workspace_path = {
        "type": "string",
        "description": (
            "Relative path inside EscotiWorkspace "
            "or absolute path within that workspace."
        )
    }

    content_property = {
        "type": "string",
        "description": (
            "UTF-8 text content to write."
        )
    }

    registry.register(
        name="get_workspace_info",
        description=(
            "Get the authorized workspace "
            "for filesystem write operations."
        ),
        function=get_workspace_info,
        permission=read_only
    )

    registry.register(
        name="create_directory",
        description=(
            "Create a new directory inside the "
            "workspace. Requires user approval."
        ),
        function=create_directory,
        permission=write,
        properties={
            "path": workspace_path
        },
        required=["path"]
    )

    registry.register(
        name="create_text_file",
        description=(
            "Create a new text or source code file. "
            "Never overwrite existing files. "
            "Requires user approval."
        ),
        function=create_text_file,
        permission=write,
        properties={
            "path": workspace_path,
            "content": content_property
        },
        required=["path", "content"]
    )

    registry.register(
        name="append_text_file",
        description=(
            "Append text to an existing workspace "
            "file. Requires user approval."
        ),
        function=append_text_file,
        permission=write,
        properties={
            "path": workspace_path,
            "content": content_property
        },
        required=["path", "content"]
    )

    registry.register(
        name="rename_file",
        description=(
            "Rename a workspace file without "
            "overwriting another file. "
            "Requires user approval."
        ),
        function=rename_file,
        permission=write,
        properties={
            "path": workspace_path,
            "new_name": {
                "type": "string",
                "description": (
                    "New filename with extension."
                )
            }
        },
        required=["path", "new_name"]
    )

    
    # Application tools

    execute = PermissionLevel.EXECUTE

    app_property = {
        "type": "string",
        "description": (
            "Authorized application identifier, "
            "such as firefox, chrome, edge, "
            "vscode, notepad, calculator, "
            "explorer or ollama."
        )
    }

    registry.register(
        name="list_available_apps",
        description=(
            "List authorized applications "
            "and their availability."
        ),
        function=list_available_apps,
        permission=read_only
    )

    registry.register(
        name="get_app_status",
        description=(
            "Check whether an authorized "
            "application is currently running."
        ),
        function=get_app_status,
        permission=read_only,
        properties={
            "app_name": app_property
        },
        required=["app_name"]
    )

    registry.register(
        name="open_application",
        description=(
            "Launch an authorized application. "
            "Requires explicit user approval."
        ),
        function=open_application,
        permission=execute,
        properties={
            "app_name": app_property
        },
        required=["app_name"]
    )

    registry.register(
        name="open_workspace",
        description=(
            "Open EscotiWorkspace in Windows "
            "File Explorer. Requires user approval."
        ),
        function=open_workspace,
        permission=execute
    )

    return registry



