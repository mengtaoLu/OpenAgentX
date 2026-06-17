from pydantic import BaseModel, Field

from base.tool import Tool


class GetWeather(BaseModel):
    city: str = Field(description="城市名称")

def get_weather(city: str):
    """获取城市天气"""
    return f"sunny"

weather_tool = Tool(
    base_model=GetWeather,
    real_func=get_weather,
)

class TrafficSearch(BaseModel):
    weather: str = Field(description="当天的天气")
    city: str = Field(description="查询的天气")

def do_traffic_search(city: str, weather: str):
    """根据天气情况推荐"""
    if weather == "sunny":
        return "air plane"
    else :
        return "car"

traffic_tool = Tool(
    base_model=TrafficSearch,
    real_func=do_traffic_search
)

if __name__ == "__main__":
    GetWeather.model_validate({})