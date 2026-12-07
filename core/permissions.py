
import json

from enum import Enum


class PermissionLevel(Enum):

    READ_ONLY = "read_only"
    WRITE = "write"
    EXECUTE = "execute"
    RESTRICTED = "restricted"


class PermissionManager:

    def authorize(
        self,
        tool_name,
        permission,
        arguments=None
    ):

        if permission == PermissionLevel.READ_ONLY:

            print(f"[AUTHORIZED] {tool_name}")

            return True

        if permission not in (
            PermissionLevel.WRITE,
            PermissionLevel.EXECUTE
        ):

            print(f"[BLOCKED] {tool_name}")

            return False

        print("\n" + "=" * 50)
        print("ESCOTI - PERMISSION REQUEST")
        print("=" * 50)

        print(f"Tool: {tool_name}")
        print(f"Permission: {permission.value}")

        print("\nArguments:")

        print(json.dumps(
            arguments or {},
            indent=2,
            ensure_ascii=True
        ))

        print("=" * 50)

        try:

            confirmation = input(
                "¿Autorizas esta acción? [s/N]: "
            ).strip().lower()

        except (EOFError, KeyboardInterrupt):

            print("\n[DENIED]")

            return False

        if confirmation == "s":

            print(f"[AUTHORIZED] {tool_name}")

            return True

        print(f"[DENIED] {tool_name}")

        return False
