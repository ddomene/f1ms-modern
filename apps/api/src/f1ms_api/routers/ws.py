"""Live 2D Race Replay WebSocket streaming lap snapshots & SVG track telemetry."""

from __future__ import annotations

import asyncio
import json

from f1ms_importers import CIRCUITS_CATALOG, get_circuit
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from f1ms_api.db.orm_models import GrandPrixRecord
from f1ms_api.db.session import get_session_factory

router = APIRouter(tags=["Live Telemetry WebSocket"])


@router.websocket("/ws/grand-prix/{gp_id}")
async def stream_grand_prix_replay(websocket: WebSocket, gp_id: str, speed: str = "2") -> None:
    await websocket.accept()
    try:
        async with get_session_factory()() as db:
            gp = (await db.execute(select(GrandPrixRecord).where(GrandPrixRecord.id == gp_id))).scalar_one_or_none()
        if gp is None or gp.status != "FINISHED" or not gp.snapshots_json:
            await websocket.send_json({"type": "error", "detail": "GP aún no simulado o finalizado."})
            await websocket.close()
            return

        circ = get_circuit(gp.circuit_slug) or CIRCUITS_CATALOG[0]
        snapshots = json.loads(gp.snapshots_json)
        events = json.loads(gp.events_json or "[]")
        events_by_lap: dict[int, list[dict]] = {}
        for ev in events:
            events_by_lap.setdefault(int(ev["lap"]), []).append(ev)

        await websocket.send_json(
            {
                "type": "init",
                "gp_name": gp.gp_name,
                "circuit_name": circ.name,
                "total_laps": len(snapshots),
                "svg_points": circ.svg_points,
            }
        )

        delay_map = {"1": 0.65, "2": 0.32, "5": 0.12, "instant": 0.01}
        delay = delay_map.get(speed, 0.30)

        for snap in snapshots:
            lap_num = int(snap["lap"])
            await websocket.send_json(
                {
                    "type": "lap",
                    "snapshot": snap,
                    "events": events_by_lap.get(lap_num, []),
                }
            )
            await asyncio.sleep(delay)

        await websocket.send_json({"type": "complete", "security_seal": gp.security_seal})
        await websocket.close()
    except WebSocketDisconnect:
        return
