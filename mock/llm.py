from typing import Sequence

from base.llm import LLM, ModelOutput
from base.messages import Message,ToolMessage
from base.tool import Tool, ToolCall


class FakeLLM(LLM):
    def generate(self,
                 messages: Sequence[Message],
                 tools: Sequence[Tool]) -> ModelOutput:
        if any(isinstance(message,ToolMessage) for message in messages):
            return ModelOutput(
                content="广州的天气是晴天！",
                finish_reason="stop"
            )

        return ModelOutput(
            content="",
            finish_reason="tool_calls",
            tool_calls=[
                ToolCall(
                    call_id="abc1",
                    tool_name="get_weather",
                    parameters={"city":"guangzhou"}
                )
            ]
        )