from openai import _exceptions
from dotenv import load_dotenv
from tools import tools, tool_register, validate_tool_arguments
from config import model, model_name, MAX_LLM_CALL, MAX_TOOL_CALL
from json import loads, dumps, JSONDecodeError
from copy import deepcopy
import sys

load_dotenv()

def get_response(conversation):
    llm_call_count = 0
    tool_call_count = 0
    force_final_response = False
    tool_limit_instruction_added = False
    if model is None:
        print("Bot: LLM Client Initialization failed. Try again later.")
        sys.exit(1)
    response = "Unable to generate a final response."
    request_message = deepcopy(conversation)

    while llm_call_count < MAX_LLM_CALL:
        try:
            is_final_llm_call = (llm_call_count == MAX_LLM_CALL - 1) or force_final_response
            if is_final_llm_call:
                request_message.append({"role": "system", "content": "This is the final llm call for the user query, so give a final response with available information and ask the user to type 'continue' to continue from where things left."})
            if tool_call_count == 2 and not tool_limit_instruction_added:
                request_message.append({"role": "system", "content": "Only one more tool call can be called for this user query. So make sure to use tool call only once and then create a final response for the query. If it requires more, ask the user to say continue in next query."})
                tool_limit_instruction_added = True
        
            result = model.chat.completions.create(
                        model=model_name,
                        messages= request_message,
                        tools= tools,
                        tool_choice="none" if is_final_llm_call else "auto",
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
                response = model_message.content or "Response not generated"

                final_message = {
                    "role": "assistant", 
                    "content": response
                }
                conversation.append(deepcopy(final_message))
                request_message.append(final_message)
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
                conversation.append(deepcopy(model_response))
                request_message.append(model_response)
            
            for tool_call in model_tools:
                function_name = tool_call.function.name
                if is_final_llm_call:
                    tool_result = {"error": "Tool execution is disabled for the final LLM call."}
                elif tool_call_count >= MAX_TOOL_CALL:
                    force_final_response = True
                    tool_result = {"error": "Tool execution limit reached. Tool execution skipped."}
                else:
                    try:
                        function_arguments = loads(tool_call.function.arguments)
                        if not isinstance(function_arguments, dict):
                            tool_result = {"error": "Tool arguments must be a JSON object."}
                        elif function_name not in tool_register:   
                            tool_result = {
                                "error": f"Tool {function_name} is not implemented yet!"
                            } 
                        else:
                            validation_error = validate_tool_arguments(function_name, function_arguments)
                            if validation_error:
                                tool_result = validation_error
                            else:
                                tool_call_count += 1
                                tool_function = tool_register[function_name]
                                tool_result = tool_function(**function_arguments)

                                                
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

                conversation.append(deepcopy(tool_response))

        except _exceptions.AuthenticationError:
            return save_assistant_response(conversation, "Invalid API Key! Check the API key.")

        except _exceptions.PermissionDeniedError:
            return save_assistant_response(conversation, "Access Denied! Check the access permission.")

        except _exceptions.RateLimitError:
            return save_assistant_response(conversation, "Rate Limit Exceeded! Retry after waiting some time.")

        except _exceptions.BadRequestError:
            return save_assistant_response(conversation, "Invalid request parameter or payload! Check and provide valid request.")

        except _exceptions.NotFoundError:
            return save_assistant_response(conversation, "Incorrect endpoint or Model name! Check the endpoint/model configurations.")

        except _exceptions.APITimeoutError:
            return save_assistant_response(conversation, "Request Timeout! Retry again.")

        except _exceptions.APIConnectionError:
            return save_assistant_response(conversation, "Connection Issue! Check the API and network configurations and Retry later.")

        except _exceptions.InternalServerError:
            return save_assistant_response(conversation, "Error occurred in Server! Retry later.")

        except _exceptions.UnprocessableEntityError:
            return save_assistant_response(conversation, "Some unexpected format error occurred. Retry later.")
            
        except Exception:
            return save_assistant_response(conversation, "Unexpected error occured at API client! Retry later.")

        
    return save_assistant_response(conversation, response)

def save_assistant_response(conversation, response):
    conversation.append({
        "role": "assistant",
        "content": response
    })
    return response
