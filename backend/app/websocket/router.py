from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError

from app.core.security import decode_token
from app.websocket.manager import manager

router = APIRouter()


@router.websocket("/ws/{report_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    report_id: str,
    token: str,
) -> None:
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        token_type = payload.get("type")
        if not user_id or token_type != "access":
            await websocket.close(code=4001)
            return
    except JWTError:
        await websocket.close(code=4001)
        return

    await manager.connect(websocket)
    try:
        await manager.listen_and_forward(websocket, report_id)
    except WebSocketDisconnect:
        pass
