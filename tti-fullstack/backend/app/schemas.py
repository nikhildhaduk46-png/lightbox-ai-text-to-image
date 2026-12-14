from typing import Literal, Optional

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(..., max_length=1000)
    negative_prompt: str = Field("", max_length=1000)
    backend: Literal["api", "local"] = "api"
    model: Optional[str] = None  # model ka label (GET /api/models se)
    width: int = 512
    height: int = 512
    steps: Optional[int] = None
    guidance: float = 7.0
    seed: Optional[int] = None
