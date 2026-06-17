from typing import Protocol, Sequence, Literal, Self

from pydantic import BaseModel, Field, model_validator

from base.messages import Message
from base.tool import Tool, ToolCall


class LLM(Protocol):
    def generate(self,
                 messages: Sequence[Message],
                 tools: Sequence[Tool]) -> ModelOutput:
        """执行任务，回答问题"""
        ...


class ModelOutput(BaseModel):
    content: str | None = None
    tool_calls: list[ToolCall] = Field(default_factory=list)
    finish_reason: Literal["stop","tool_calls"]

    @model_validator(mode="after")
    def validate_output(self) -> Self:
        if self.finish_reason == "stop":
            if self.tool_calls is not None and len(self.tool_calls) > 0:
                raise ValueError(
                    "tool_calls must be None when finish reason is stop"
                )

            if not self.content:
                raise ValueError(
                    "content cannot be None when finish reason is stop"
                )
        elif self.finish_reason == "tool_calls":
            if self.tool_calls is None or len(self.tool_calls) == 0:
                raise ValueError("tool_calls cannot be None or empty when finish reason is tool_calls")

        return self