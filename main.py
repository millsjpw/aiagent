import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import argparse
from prompts import system_prompt
from functions.call_function import available_functions, call_function

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in .env")
    client = genai.Client(api_key=api_key)
    
    for _ in range(20):
        done = work(client, messages, args)
        if done:
            break
        
    if not done:
        print("Max iterations reached without completion.")
        exit(1)

def work(client, messages, args):
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0
        ),
    )
    
    if response.candidates and len(response.candidates) > 0:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if response.usage_metadata and args.verbose:
        print("User prompt: ", args.user_prompt)
        print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
        print("Response tokens: ", response.usage_metadata.candidates_token_count)
    
    if response.function_calls and len(response.function_calls) > 0:
        func_results = []
        for func_call in response.function_calls:
            function_call_result = call_function(func_call, verbose=args.verbose)
            if function_call_result.parts is None or len(function_call_result.parts) == 0:
                raise Exception("No parts in function call result")
            fn_resp = function_call_result.parts[0].function_response
            if fn_resp is None:
                raise Exception("No response in function call result part")
            if fn_resp.response is None:
                raise Exception("No response field in function call result part")
            func_results.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
                
        messages.append(types.Content(role="user", parts=func_results))
        return False
    else:
        print("Final response:", response.text)
        return True

if __name__ == "__main__":
    main()
