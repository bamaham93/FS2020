import asyncio
import hmac
import json
import sqlite3
import uuid
from time import time
from contextlib import suppress
from contextlib import closing

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer


def is_id(value):
    try:
        return isinstance(value, str) and str(uuid.UUID(value)) == value
    except ValueError:
        return False


def wire(kind, **fields):
    return {"v": 1, "kind": kind, **fields}


def handle(db, frame):
    """Return frames only after transaction commit. This pilot has exactly one peer."""
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS inbox (id TEXT PRIMARY KEY, body TEXT, result TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS outbox (id TEXT PRIMARY KEY, body TEXT, attempts INTEGER DEFAULT 0, due REAL DEFAULT 0)")
        conn.execute("BEGIN IMMEDIATE")
        kind = frame.get("kind")
        if ((kind == "ack" and set(frame) == {"v", "kind", "ref"}) or
                (kind == "reject" and set(frame) == {"v", "kind", "ref", "code"})) and is_id(frame["ref"]):
            conn.execute("DELETE FROM outbox WHERE id=?", (frame["ref"],))
            return []
        mid = frame.get("id")
        if not is_id(mid):
            raise ValueError("missing message ID")
        payload = frame.get("payload")
        if kind != "message" or set(frame) != {"v", "kind", "id", "type", "payload"}:
            return [wire("reject", ref=mid, code="invalid_message")]
        if frame["type"] != "pilot.echo":
            return [wire("reject", ref=mid, code="unsupported_type")]
        if (not isinstance(payload, dict) or set(payload) != {"text"}
                or not isinstance(payload["text"], str) or len(payload["text"]) > 256):
            return [wire("reject", ref=mid, code="invalid_payload")]
        body = json.dumps(frame, sort_keys=True, ensure_ascii=True)
        existing = conn.execute("SELECT body,result FROM inbox WHERE id=?", (mid,)).fetchone()
        if existing and existing[0] != body:
            return [wire("reject", ref=mid, code="conflicting_id")]
        if existing:
            result_id = existing[1]
        else:
            result_id = str(uuid.uuid4())
            result = wire("message", id=result_id, type="pilot.result",
                          payload={"ref": mid, "text": payload["text"]})
            conn.execute("INSERT INTO inbox VALUES (?,?,?)", (mid, body, result_id))
            conn.execute("INSERT INTO outbox (id, body) VALUES (?,?)", (result_id, json.dumps(result)))
        return [wire("ack", ref=mid)]


def due_messages(db):
    now = time()
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS outbox "
                     "(id TEXT PRIMARY KEY, body TEXT, attempts INTEGER DEFAULT 0, due REAL DEFAULT 0)")
        conn.execute("BEGIN IMMEDIATE")
        rows = conn.execute("SELECT id,body,attempts FROM outbox WHERE due<=? AND attempts<6 "
                            "ORDER BY due LIMIT 16", (now,)).fetchall()
        for mid, _, attempts in rows:
            conn.execute("UPDATE outbox SET attempts=?,due=? WHERE id=?",
                         (attempts + 1, now + min(60, 2 ** attempts), mid))
        return [json.loads(row[1]) for row in rows]


class Pilot(AsyncWebsocketConsumer):
    def __init__(self, *args, token, db, **kwargs):
        super().__init__(*args, **kwargs)
        self.auth = b"Bearer " + token.encode("ascii")
        self.db = db

    async def connect(self):
        headers = self.scope["headers"]
        credentials = [value for name, value in headers if name == b"authorization"]
        # Native, token-authenticated clients only; reject browser-origin connections.
        if (len(credentials) != 1 or not hmac.compare_digest(credentials[0], self.auth)
                or any(name == b"origin" for name, _ in headers)):
            await self.close(code=1008)
            return
        await self.accept()
        self.sender = asyncio.create_task(self.send_pending())

    async def send_pending(self):
        while True:
            for frame in await sync_to_async(due_messages)(self.db):
                await self.send(text_data=json.dumps(frame))
            await asyncio.sleep(0.25)

    async def disconnect(self, code):
        if hasattr(self, "sender"):
            self.sender.cancel()
            with suppress(asyncio.CancelledError):
                await self.sender

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None or len(text_data.encode("utf-8")) > 4096:
            await self.close(code=1009)
            return
        try:
            frame = json.loads(text_data)
            if not isinstance(frame, dict) or type(frame.get("v")) is not int or frame["v"] != 1:
                raise ValueError("invalid version")
            frames = await sync_to_async(handle)(self.db, frame)
        except (ValueError, RecursionError):
            await self.close(code=1008)
            return
        for frame in frames:
            await self.send(text_data=json.dumps(frame))
