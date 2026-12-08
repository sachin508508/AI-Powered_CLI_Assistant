from openai import _exceptions
from dotenv import load_dotenv
from tools import tools, tool_register
from config import model, model_name
from json import loads, dumps, JSONDecodeError
import sys

load_dotenv()

def get_response(conversation):
    llm_call_count = 0
    tool_call_count = 0
    tool_limit_instruction_added = False
    if model is None:
        print("Bot: LLM Client Initialization failed. Try again later.")
        sys.exit(1)
    response = "Unable to generate a final response."
    request_message = list(conversation)

    while llm_call_count < 5:
        try:
            if llm_call_count == 4:
                request_message.append({"role": "system", "content": "This is the final llm call for the user query, so give a final response with whatever done and ask the user to type continue to continue from where things left. dont make any tool call at this final response, just provide the final response with the available content."})
            if tool_call_count == 2 and not tool_limit_instruction_added:
                request_message.append({"role": "system", "content": "Only one more tool call can be called for this user query. So make sure to use tool call only once and then create a final response for the query. If it requires more, ask the user to say continue in next query."})
                tool_limit_instruction_added = True
        
            result = model.chat.completions.create(
                        model=model_name,
                        messages= request_message,
                        tools= tools,
                        tool_choice="none" if llm_call_count == 4 else "auto",
                        extra_body={"thinking": {"type": "disabled"}},
                        #timeout=45.0
                        #reasoning_effort="low"
                    )
            print(f"call from llm {llm_call_count+1}")
            llm_call_count += 1
            model_message = result.choices[0].message
            model_tools = model_message.tool_calls
            model_response = {"role": "assistant", "content": model_message.content}
            if not model_tools:
                response = model_message.content
                if response is None:
                    response = "Response not generated"
                break
            else:
                model_response["tool_calls"] = [
                    {
                        "id": toolcall.id,
                        "type": "function",
                        "function": {
                            "name": toolcall.function.name,
                            "arguments": toolcall.function.arguments
                        }
                    } for toolcall in model_tools
                ]
                conversation.append(model_response)
                request_message.append(model_response)
            
            for tool_call in model_tools:
                tool_call_count += 1
                function_name = tool_call.function.name
                if tool_call_count > 3:
                    tool_result = {"error": "Tool execution limit reached. Tool execution skipped."}
                else:
                    try:
                        function_arguments = loads(tool_call.function.arguments)
                        if not isinstance(function_arguments, dict):
                            tool_result = {"error": "Tool arguments must be a JSON object."}
                        elif function_name in tool_register:     
                            tool_result = tool_register[function_name](**function_arguments)
                        else:
                            tool_result = {
                                "error": f"Tool {function_name} is not implemented yet!"
                            }

                                                
                    except JSONDecodeError:
                        tool_result = {"error": "Invalid JSON format provided for function arguments."}
                    except TypeError:
                        tool_result = {"error": "Arguments are invalid or doesn't match the requirements."}
                    except Exception:
                        tool_result = {"error": "Unexpected error occurred during tool execution."}
                tool_response = {
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": dumps(tool_result)
                }
                
                request_message.append(tool_response)

                conversation.append(tool_response)

        except _exceptions.AuthenticationError:
            return "Invalid API Key! Check the API key."

        except _exceptions.PermissionDeniedError:
            return "Access Denied! Check the access permission."

        except _exceptions.RateLimitError:
            return "Rate Limit Exceeded! Retry after waiting some time."

        except _exceptions.BadRequestError:
            return "Invalid request parameter or payload! Check and provide valid request."

        except _exceptions.NotFoundError:
            return "Incorrect endpoint or Model name! Check the endpoint/model configurations."

        except _exceptions.APITimeoutError:
            return "Request Timeout! Retry again."

        except _exceptions.APIConnectionError:
            return "Connection Issue! Check the API and network configurations and Retry later."

        except _exceptions.InternalServerError:
            return "Error occurred in Server! Retry later."

        except _exceptions.UnprocessableEntityError:
            return "Some unexpected format error occurred. Retry later."
            
        except Exception:
            return "Unexpected error occured at API client! Retry later."

        
    return response


# # Below code for Testing purpose only.
# user_query = input("You: ")
# final_response = get_response(user_query)
# print(f"\n\n\nBot: {final_response}")