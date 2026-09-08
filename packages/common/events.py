"""Versioned domain event envelope + автобус constants."""
from __future__ import annotations
import uuid, datetime
from pydantic import BaseModel, Field
TOPICS = ["atlas.source.events","atlas.ingestion.events","atlas.schema.events","atlas.quality.events",
    "atlas.pipeline.events","atlas.execution.events","atlas.alert.events","atlas.audit.events"]
EVENT_TYPES = ["SourceCreated","SourceUpdated","DatasetDiscovered","ProfileCompleted","SchemaDetected",
    "SchemaChanged","QualityCheckStarted","QualityCheckCompleted","AnomalyDetected","PipelineCreated",
    "PipelineStarted","PipelineCompleted","PipelineFailed","IncidentCreated","IncidentResolved"]
class Event(BaseModel):
    event_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    event_type: str
    version: int = 1
    source_id: str = ""
    dataset_id: str = ""
    timestamp: str = Field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    payload: dict = {}
    trace_id: str = ""
