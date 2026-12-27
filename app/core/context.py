from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Request


@dataclass(frozen=True)
class ClientInfo:
    ip: str
    request_id: str | None


def get_client_info(request: Request) -> ClientInfo:
    # Behind a proxy, start uvicorn with --proxy-headers --forwarded-allow-ips=<proxy ip>.
    ip = request.client.host if request.client else "unknown"
    return ClientInfo(ip=ip, request_id=getattr(request.state, "request_id", None))


Client = Annotated[ClientInfo, Depends(get_client_info)]
