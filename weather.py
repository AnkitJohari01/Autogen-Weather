import os
import asyncio
import requests
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient

from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# Optionally set fallback default if not found in .env, or just use os.getenv
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# 1. Define a model client (Gemini via OpenAI compatibility API)
model_client = OpenAIChatCompletionClient(
    model="gemini-2.5-flash",
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# 2. Define weather retrieval tool function
async def get_weather(city: str) -> str:
    """
    Fetch the current weather from OpenWeatherMap API for a given city.
    """
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric",
        }
        response = requests.get(url, params=params)
        data = response.json()

        if response.status_code != 200 or "weather" not in data:
            return f"⚠️ Could not fetch weather for '{city}'."

        desc = data["weather"][0]["description"].capitalize()
        temp = data["main"]["temp"]
        location = data["name"]
        return f"📍 {location}: {desc}, {temp}°C"
    
    except Exception as e:
        return f"❌ Error fetching weather: {str(e)}"


# 3. Define the AssistantAgent with the tool and streaming
agent = AssistantAgent(
    name="weather_agent",
    model_client=model_client,
    tools=[get_weather],
    system_message=(
        "You are a helpful weather assistant. If the user asks about weather, "
        "use the 'get_weather' tool to find real-time information."
    ),
    reflect_on_tool_use=True,
    model_client_stream=True,
)

# 4. Define an async function to get responses (useful for frontend integration)
async def get_weather_response(query: str) -> str:
    result = await agent.run(task=query)
    # Return the content of the final message
    return result.messages[-1].content

# 5. Main entrypoint (use Console to display response stream)
async def main():
    await Console(agent.run_stream(task="What is the weather in Paris?"))
    await model_client.close()


# 5. Run the async main function
if __name__ == "__main__":
    asyncio.run(main())