import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load the API key from your .env file
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

print("--- Checking available Google AI Models ---")

try:
    genai.configure(api_key=GOOGLE_API_KEY)
    
    print("Successfully configured API key.")
    print("Models that support 'generateContent':")
    
    # List all models and filter for the ones you can use
    for m in genai.list_models():
      if 'generateContent' in m.supported_generation_methods:
        print(f"  - {m.name}")

except Exception as e:
    print(f"\nAn error occurred: {e}")
    print("Please double-check that your GOOGLE_API_KEY in the .env file is correct.")

print("\n--- Check complete ---")