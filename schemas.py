from __future__ import annotations
from pydantic import BaseModel, Field, ValidationError
from typing import Any, Dict, List, Literal, Optional
import json, zlib, hashlib

# ---------- canonicalization and hashing ----------

def canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def crc32_hex(b: bytes) -> str:
    return f"{zlib.crc32(b) & 0xFFFFFFFF:08X}"

def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

# ---------- message schemas ----------

class Spec(BaseModel):
    type: Literal["SPEC"] = "SPEC"
    id: str
    contract: Dict[str, Any]
    tools: Optional[List[str]] = None
    crc32: Optional[str] = None
    sha256: Optional[str] = None

class Candidate(BaseModel):
    type: Literal["CANDIDATE"] = "CANDIDATE"
    spec_id: str
    value: Any
    rationale: str
    schema_ok: bool
    crc32: Optional[str] = None
    sha256: Optional[str] = None

class Check(BaseModel):
    type: Literal["CHECK"] = "CHECK"
    spec_id: str
    test: Literal["unit", "arith", "schema", "retrieval"]
    result: Literal["pass", "fail"]
    score: float
    artifact_sha256: Optional[str] = None

class Challenge(BaseModel):
    type: Literal["CHALLENGE"] = "CHALLENGE"
    spec_id: str
    evidence: Dict[str, Any]
    novelty: float

class Belief(BaseModel):
    type: Literal["BELIEF"] = "BELIEF"
    spec_id: str
    p: float
    support: List[str] = []
    notes: str = ""

class Final(BaseModel):
    type: Literal["FINAL"] = "FINAL"
    status: Literal["accept", "repair", "escalate"]
    map_assignment: Optional[Dict[str, Any]] = None
    root: Optional[str] = None

# ---------- helpers ----------

def attach_hashes(msg: BaseModel) -> BaseModel:
    data = msg.model_dump()
    b = canonical_bytes(data)
    data["crc32"] = crc32_hex(b)
    data["sha256"] = sha256_hex(b)
    return msg.__class__(**data)