from typing import Any, Optional


def success_response(
    data: Any = None,
    message: str = "Success",
    status_code: int = 200
) -> dict:
    return {
        "success": True,
        "message": message,
        "status_code": status_code,
        "data": data
    }