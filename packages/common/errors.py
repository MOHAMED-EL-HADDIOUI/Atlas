"""Typed errors: code/message/details/retryable/severity/correlation_id."""
from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from enum import Enum

class Severity(str, Enum):
    LOW="LOW"; MEDIUM="MEDIUM"; HIGH="HIGH"; CRITICAL="CRITICAL"

NON_RETRYABLE = {"INVALID_CREDENTIALS","SCHEMA_INCOMPATIBILITY","AUTHORIZATION_FAILURE",
    "INVALID_SQL","DATA_CONTRACT_VIOLATION","POLICY_DENIED"}

@dataclass
class AtlasError(Exception):
    code: str
    message: str
    details: dict = field(default_factory=dict)
    severity: Severity = Severity.MEDIUM
    correlation_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    @property
    def retryable(self) -> bool:
        return self.code not in NON_RETRYABLE
    def to_dict(self): return {"code":self.code,"message":self.message,"details":self.details,
        "retryable":self.retryable,"severity":self.severity.value,"correlation_id":self.correlation_id}
