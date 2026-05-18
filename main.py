import os
import argparse
from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from call_function import call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    prompt = args.user_prompt

    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info, 
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file]
    )

    config = types.GenerateContentConfig(
        tools = [available_functions],
        system_instruction=system_prompt
    )

    max_iter = 20
    for _ in range(max_iter):
        response = client.models.generate_content(
            model = "gemini-2.5-flash", 
            contents = messages,
            config = config
        )

        if response is None or response.usage_metadata is None:
            print("response is malformed")
            return

        if args.verbose:
            print(f"User prompt: {prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        if response.candidates:
            for candidate in response.candidates:
                if (candidate is None) or (candidate.content is None):
                    continue
                else:
                    print('messages: ', messages)
                    print('candidate.content: ', candidate.content)
                    messages.append(candidate.content)

        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if (not function_call_result.parts or
                    not function_call_result.parts[0].function_response or
                    not function_call_result.parts[0].function_response.response
                ):
                    raise RuntimeError(f"Empty function response for {function_call.name}")
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                messages.append(function_call_result)
        else:
            print(response.text)
            return

main()