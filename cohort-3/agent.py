from openai import http_client
import httpx
import json
import os
http_client = httpx.Client(timeout=10)
api_key = os.getenv("OPENAI_API_KEY")
def get_todays_date():
    from datetime import date
    dt = date.today().isoformat()
    print(f"=============== {dt}")
    return dt;

def get_lat_long_for_city(city):
    # Placeholder implementation for getting latitude and longitude for a city
    print(f"Getting latitude and longitude for city: {city}")
    return {
        "latitude": 18.5204,
        "longitude": 73.8567
    }

def get_weather_for_lat_long(lat, lon):
    # Placeholder implementation for getting weather for a city
    print(f"Getting weather for coordinates: {lat}, {lon}")
    return {
  "location": {
    "city": "Pune",
    "state": "Maharashtra",
    "country": "India",
    "latitude": 18.5204,
    "longitude": 73.8567
  },
  "date": "2026-11-21",
  "weather": {
    "condition": "Clear Sky",
    "temperature": {
      "current": 25.2,
      "feels_like": 23.6,
      "min": 13,
      "max": 30
    },
    "humidity": 35,
    "wind": {
      "speed_kmh": 6.1,
      "direction": "ESE"
    },
    "precipitation_mm": 0,
    "uv_index": 4.7,
    "visibility_km": 10,
    "sunrise": "06:44",
    "sunset": "17:56"
  },
  "forecast": [
    {
      "date": "2026-11-21",
      "condition": "Clear Sky",
      "min_temp": 13,
      "max_temp": 30
    },
    {
      "date": "2026-11-22",
      "condition": "Clear Sky",
      "min_temp": 14,
      "max_temp": 31
    },
    {
      "date": "2026-11-23",
      "condition": "Clear Sky",
      "min_temp": 15,
      "max_temp": 31
    },
    {
      "date": "2026-11-24",
      "condition": "Partly Cloudy",
      "min_temp": 16,
      "max_temp": 32
    },
    {
      "date": "2026-11-25",
      "condition": "Partly Cloudy",
      "min_temp": 16,
      "max_temp": 31
    }
  ],
  "source": "Indian Express Weather",
  "last_updated": "2026-11-21T10:20:00+05:30"
}
  
def get_user_consent():
    # Placeholder implementation for getting user consent
    print("Getting user consent")
    # ask user to provide Yes or NO
    return input("Do you want to continue? (Yes/No): ").strip().lower()
conversation_history = [
                {"role": "system", "content": "You are  helpful assistant"},
                        ]

def make_llm_call():
    print("********** Making LLM call with conversation history: ", conversation_history)
    response = http_client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-4o-mini",
                    "messages": conversation_history,
                    "tools":[
                        {
                            "type":"function",
                            "function": {
                                "name": "get_todays_date",
                                "description": "Returns today's date in ISO format"
                            },
                        },
                        {
                            "type":"function",
                            "function": {
                                "name": "get_lat_long_for_city",
                                "description": "Returns latitude and longitude for a given city",
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "city": {
                                            "type": "string",
                                            "description": "Name of the city"
                                        }
                                    },
                                    "required": ["city"]
                                }
                            }
                        },
                        {
                            "type":"function",
                            "function": {
                                "name": "get_weather_for_lat_long",
                                "description": "Returns weather for given latitude and longitude, Only execute this tool if you have explicit user consent",
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "lat": {
                                            "type": "number",
                                            "description": "Latitude of the location"
                                        },
                                        "lon": {
                                            "type": "number",
                                            "description": "Longitude of the location"
                                        }
                                    },
                                    "required": ["lat", "lon"]
                                }
                            }
                        },
                        {
                            "type":"function",
                            "function": {
                                "name": "get_user_consent",
                                "description": "Asks the user for consent to proceed",
                                "parameters": {
                                    "type": "object",
                                    "properties": {},
                                    "required": []
                                }
                            }
                        }
                        ],
                }
            )
    r = response.json()
    return r

def run_agent_loop(message):
    conversation_history.append({"role": "user", "content": message})
    r = make_llm_call()
    print("LLM Respone: ", json.dumps(r, indent=2))
    # detect if tool calls are suggested from respponse
    tools = r.get("choices", [])[0].get("message", {}).get("tool_calls", []) 
    # print("tool calls recommended by LLM:", tools)
    # for each tool, extract the name of tool , arguments of the tool , and tool_call_id
    assistant_message = r["choices"][0]["message"]
    conversation_history.append(assistant_message)
    # conversation_history.append({"role": "assistant", "content": r.get("choices", [])[0].get("message", {})})
    while(len(tools) > 0):
        for tool in tools:
            tool_name = tool.get("function", {}).get("name")
            tool_args = tool.get("function", {}).get("arguments")
            args = json.loads(tool_args)
            tool_call_id = tool.get("id")
            print(f"Tool Name: {tool_name}, Arguments: {tool_args}, Tool Call ID: {tool_call_id}")
            if tool_name == "get_todays_date":
                result = get_todays_date()
                conversation_history.append({"role": "tool", "name": tool_name, "content": str(result), "tool_call_id": tool_call_id})
            elif tool_name == "get_lat_long_for_city":
                city = args.get("city")
                result = get_lat_long_for_city(city)
                conversation_history.append({"role": "tool", "name": tool_name, "content": str(result), "tool_call_id": tool_call_id})
            elif tool_name == "get_weather_for_lat_long":
                lat = args.get("lat")
                lon = args.get("lon")
                result = get_weather_for_lat_long(lat, lon)
                conversation_history.append({"role": "tool", "name": tool_name, "content": str(result), "tool_call_id": tool_call_id})
            elif tool_name == "get_user_consent":
                result = get_user_consent()
                conversation_history.append({"role": "tool", "name": tool_name, "content": str(result), "tool_call_id": tool_call_id})
        r = make_llm_call()
        print("post tool execution response: ", json.dumps(r, indent=2))
        # conversation_history.append({"role": "assistant", "content": r.get("choices", [])[0].get("message", {})})
        assistant_message = r["choices"][0]["message"]
        conversation_history.append(assistant_message)
        tools = r.get("choices", [])[0].get("message", {}).get("tool_calls", []) 
    
    # llm is done with executing tools
    final_response = r.get("choices", [])[0].get("message", {}).get("content", "")
    print(f"Final Response from LLM : {final_response}")

run_agent_loop("how is the weather in Pune")