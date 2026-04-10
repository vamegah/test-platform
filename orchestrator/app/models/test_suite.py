from typing import Literal

from pydantic import BaseModel


class TestRunRequest(BaseModel):
    suite: str
    environment: Literal["sit", "uat", "prod"] = "sit"
    parallel: bool = False


class TestRunResponse(BaseModel):
    run_id: str
    status: str
