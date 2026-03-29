import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load the API key from your .env file
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY not found in .env file.")
else:
    genai.configure(api_key=API_KEY)
    print("API Key configured successfully.")
    print("-" * 20)
    
    print("Listing available models...\n")
    try:
        for m in genai.list_models():
            # Check if the model supports the 'generateContent' method
            if 'generateContent' in m.supported_generation_methods:
                print(f"✓ {m.name}")
    except Exception as e:
        print(f"\n--- An Error Occurred ---")
        print(f"Failed to list models. This is likely a project configuration issue.")
        print(f"Error Details: {e}")
        print("\n**Next Steps:** Please ensure you have enabled the 'Generative Language API' AND linked a billing account to your project in the Google Cloud Console.")


