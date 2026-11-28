curl -s https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {
        "role": "user",
        "content": "What is todays date"}
    ],
    "tools":[
                    {
                        "type":"function",
                        "function": {
                            "name": "get_todays_date",
                            "description": "Returns todays date in ISO format"
                        }
                    }
                    ]
  }'