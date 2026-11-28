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

conversation_history = [
                {"role": "system", "content": "You are helpful assistant"},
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
    # for each tool, extract the name of tool , arguments of the tool , and tool_call_id
    assistant_message = r["choices"][0]["message"]
    conversation_history.append(assistant_message)
    while(len(tools) > 0):
        for tool in tools:
            tool_name = tool.get("function", {}).get("name")
            tool_args = tool.get("function", {}).get("arguments")
            tool_call_id = tool.get("id")
            print(f"Tool Name: {tool_name}, Arguments: {tool_args}, Tool Call ID: {tool_call_id}")
            if tool_name == "get_todays_date":
                result = get_todays_date()
                conversation_history.append({"role": "tool", "name": tool_name, "content": str(result), "tool_call_id": tool_call_id})
        r = make_llm_call()
        print("post tool execution response: ", json.dumps(r, indent=2))
        assistant_message = r["choices"][0]["message"]
        conversation_history.append(assistant_message)
        tools = r.get("choices", [])[0].get("message", {}).get("tool_calls", []) 
    
    # llm is done with executing tools
    final_response = r.get("choices", [])[0].get("message", {}).get("content", "")
    print(f"Final Response from LLM : {final_response}")

run_agent_loop("how is the weather in Pune")