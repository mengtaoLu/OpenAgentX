from base.tool import ToolCall,Tool
from mock.llm import FakeLLM
from mock.tools import weather_tool
from base.messages import ToolMessage, Message, SystemMessage, HumanMessage, AiMessage
from base.llm import LLM


class FakeAgent:
    def __init__(self,user_input:str,llm: LLM ,system_prompt:str = None,tools:list[Tool]=None):
        """
        :param user_input: 用户输入
        :param system_prompt: 系统提示词
        :param tools: 当前绑定的工具
        :param llm: 大模型
        """
        if tools is None:
            tools = []
        if system_prompt is None:
            system_prompt = "你是一个智能助手，可以协助处理一些问题！"
        self.system_prompt = system_prompt
        self.messages: list[Message] = []
        self.user_input = user_input

        if llm is None:
            raise ValueError(f"llm not exist")
        self.llm = llm

        self.tools = tools


    def _get_tool_schemas(self):
        return [
            tool.to_openai_tool_schema()
            for tool in self.tools
        ]

    def invoke_tool(self,tool_calls: list[ToolCall]):
        """执行工具，并返回执行结果"""

        for tool_call in tool_calls:
            tool = next(
                (t for t in self.tools if tool_call.tool_name == t.real_func.__name__),
                None
            )
            if tool is None:
                self.messages.append(
                    ToolMessage(
                        content=f"tool not found: {tool_call.tool_name}",
                        call_id=tool_call.call_id,
                        tool_name=tool_call.tool_name,
                    )
                )
                continue

            result = tool.execute(tool_call)
            self.messages.append(result)


    def run_agent(self,max_times: int = 5):
        """
        执行agent runtime
        :param max_times: 最大只循环次数，超过直接截断，返回最终结果
        :return:
        """

        ## 0.初始化时，message列表清空
        self.messages = []

        ## 1.组装系统提示词
        self.messages.append(
            SystemMessage(content=self.system_prompt,)
        )
        ## 2.用户问题
        self.messages.append(
            HumanMessage(content=self.user_input)
        )
        ## 3.组装上下文
        context = f"""
    {self.system_prompt}
    用户的问题是：{self.user_input}
    
    当前可用的工具为：{self._get_tool_schemas()}
"""
        current_count = 0

        ## 进行react循环
        while current_count < max_times:
            print(f"current turn is :{current_count}")
            current_count += 1

            ## 超过循环，跳出
            if current_count >= max_times:
                break

            ## 1.执行
            observation = self.llm.generate(messages=self.messages,
                              tools=self.tools)

            self.messages.append(AiMessage(
                content=observation.content,
                tool_call=observation.tool_calls or None
            ))
            ## 2.观察
            ## 2.1 最终答案，直接返回
            if observation.finish_reason == "stop":
                return observation

            ## 3.执行工具
            if observation.tool_calls and len(observation.tool_calls) > 0:
                tool_calls = observation.tool_calls
                self.invoke_tool(tool_calls)

        print(f"超过最大循环，强制终止，并返回最终答案")
        self.messages.append(
            AiMessage(content=f"以达到最大循环，根据以上的信息，直接给出最终答案")
        )
        return self.llm.generate(messages=self.messages, tools=self.tools)


if __name__ == "__main__":
    fake_agent = FakeAgent(
        "今天的天气",
        llm=FakeLLM(),
        tools=[weather_tool],
        system_prompt=None
    )

    res = fake_agent.run_agent(max_times=5)
    for message in fake_agent.messages:
        message.print_content()
