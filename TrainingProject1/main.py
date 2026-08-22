from google import genai
from google.genai import types

client = genai.Client(api_key="AQ.Ab8RN6LMDOMgMVtf3RXPsIMHnNh4l_WJH_y7qdsIfIerkOwAug")

conversation = []

while True:
  user_input = input("enter the query ")

  if (user_input.lower() == "exit"):
    print("Goodbye")
    break
  
  conversation.append(
      {
          "role": "user",
          "parts": [{"text": user_input}]
      }
  )

  topic = "stats"

  prompt = f"""
    You are a teacher 
    Explain {topic} in simple language or template
  """


  response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=user_input,
  )

  conversation.append(
      {
          "role": "model",
          "parts": [{"text": response.text}]
      }
  )

  print(response.text)
