from typing import Any, Dict


class Message:
    def __init__(self, role,content):
        self.role = role
        self.content = content

    def print_content(self):
        print(f"=========={self.role}==========")
        print(self.content)

class ToolMessage(Message):
    """工具返回的结果"""
    def __init__(self,call_id:str,tool_name:str, content:str):
        super().__init__("tool",content)
        self.call_id = call_id
        self.tool_name = tool_name

    def print_content(self):
        print(f"=========={self.role}==========")
        print(f"call_id: {self.call_id}")
        print(f"tool_name: {self.tool_name}")
        print(f"content: {self.content}")

class AiMessage(Message):
    def __init__(self, content:str, tool_call:list[Dict[str, Any]] = None):
        super().__init__("ai",content)
        self.tool_call = tool_call

    def print_content(self):
        print(f"=========={self.role}==========")
        print(self.content)

        if self.tool_call:
            for tool_call in self.tool_call:
                print(f"==========tool_call==========")
                print(tool_call)

class HumanMessage(Message):
    def __init__(self, content:str):
        super().__init__("human",content)

class SystemMessage(Message):
    def __init__(self, content:str):
        super().__init__("system",content)