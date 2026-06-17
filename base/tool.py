from typing import Callable,Type

from pydantic import BaseModel, Field, ValidationError
import inspect

from base.messages import ToolMessage


class Tool:
    def __init__(self,base_model:Type[BaseModel],real_func:Callable):
        self.base_model = base_model
        self.real_func = real_func
        self.tool_schema = self.to_openai_tool_schema()
        self.tool_name = self.real_func.__name__
        self._validate_model_func()

    def to_openai_tool_schema(self):
        """将函数转换成标准的openai tool schema"""
        ## 函数的描述
        func_dec = inspect.getdoc(self.real_func)
        ## 函数名称
        tool_name = self.real_func.__name__
        if not func_dec:
            raise ValueError(f"{tool_name}")
        ## 返回的dict
        model_json =  self.base_model.model_json_schema()

        return {
            "type": "function",
            "function": {
                "name": tool_name,
                "description": func_dec,
                "parameters": model_json
            }
        }

    def _validate_model_func(self):
        """校验BaseModel和func的参数是否一致"""

        ## BaseModel的keys
        model_fields = set(self.base_model.model_fields.keys())

        ## func的keys
        signature = inspect.signature(self.real_func)
        func_params = {
            name
            for name,param in signature.parameters.items()
            if param.kind in (
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                inspect.Parameter.KEYWORD_ONLY
            )
        }

        if model_fields!= func_params:
            raise ValueError(
                f"Tool schema mismatch: "
                f"model_fields: {model_fields} , func_params: {func_params}"
            )

    def _validate_tool_params(self,tool_call:ToolCall):
        """校验tool call给出的参数对不对"""
        ## 1.校验工具名称
        if self.tool_name != tool_call.tool_name:
            raise NameError(f"current tool is {self.tool_name},tool call name is {tool_call.tool_name}")

        ## 2.校验参数
        validate_param = self.base_model.model_validate(tool_call.parameters)

        return validate_param.model_dump()

    def execute(self,tool_call:ToolCall) -> ToolMessage:
        """工具执行的方法，负责校验参数，捕获错误，执行函数"""
        try:
            validated_result = self._validate_tool_params(tool_call)
            ## 执行工具
            result = self.real_func(**validated_result)
            return ToolMessage(
                content=result,
                call_id=tool_call.call_id,
                tool_name=tool_call.tool_name,
            )
        except NameError as e:
            return ToolMessage(content=str(e),call_id=tool_call.call_id,tool_name=tool_call.tool_name)
        except ValidationError as e:
            return ToolMessage(content=str(f"参数校验失败，错误原因：{e}"),call_id=tool_call.call_id,tool_name=tool_call.tool_name)

class ToolCall(BaseModel):
    call_id: str
    tool_name: str
    parameters: dict


if __name__ == '__main__':
    # def get_weather(city:str):
    #     """f"""
    #     return f"{city} is sunny"
    #
    # class GetWeather(BaseModel):
    #     city: str = Field( description="城市名称")
    #
    # tool = Tool(base_model=GetWeather,real_func=get_weather)
    #
    # print(tool.to_openai_tool_schema())
    #
    # tool._validate_params()
    #
    # b = tool.base_model.model_validate({
    #     "citys": "a"
    # })
    #
    # print(f"b is ==== {b}")
    tool_call = ToolCall(
        call_id="call_id",
        tool_name="tool_name",
        parameters={}
    )

    tool_message = ToolMessage(
        content= str(tool_call)
    )
    tool_message.print_content()
