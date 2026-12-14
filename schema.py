from pydantic import BaseModel, ConfigDict


class RepairOrder(BaseModel):
  model_config=ConfigDict(strict=True, extra="forbid")
  device: str | None
  fault: str | None
  preferred_date: str | None
  contact: str | None
  is_order: bool