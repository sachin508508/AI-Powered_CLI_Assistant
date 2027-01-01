from openai import AuthenticationError, PermissionDeniedError, RateLimitError, BadRequestError, UnprocessableEntityError, APIConnectionError, APITimeoutError, NotFoundError, InternalServerError
from tools import tools, tool_register, validate_tool_arguments
from config import model, model_name, MAX_LLM_CALL, MAX_TOOL_CALL
from json import loads, dumps, JSONDecodeError
import logging
from copy import deepcopy
import sys

logging.basicConfig(level=logging.ERROR)

def get_response(conversation):
    llm_call_count = 0
    tool_call_count = 0
    force_final_response = False
    tool_limit_instruction_added = False
    if model is None:
        print("Bot: LLM Client Initialization failed. Check your API configuration and restart the application.\n")
        sys.exit(1)
    response = "Unable to generate a final response."
    request_message = deepcopy(conversation)

    while llm_call_count < MAX_LLM_CALL:
        try:
            if tool_call_count >= MAX_TOOL_CALL and not tool_limit_instruction_added:
                request_message.append({"role": "system", "content": "The tool execution limit has been reached. Do not request further tools. Provide a final response using the available information."})
                tool_limit_instruction_added = True
                force_final_response = True
            is_final_llm_call = (llm_call_count == MAX_LLM_CALL - 1) or force_final_response
            if is_final_llm_call:
                request_message.append({"role": "system", "content": "This is the final llm call for the user query, so give a final response with available information and ask the user to type 'continue' to continue from where things left."})
                force_final_response = True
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
                request_message.append(model_response)
                tool_responses = []
            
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
                        logging.exception("Unexpected error occurred during tool execution.")
                        tool_result = {"error": "Unexpected error occurred during tool execution."}
                tool_response = {
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": dumps(tool_result)
                }
                
                request_message.append(tool_response)
                tool_responses.append(tool_response)

            conversation.append(deepcopy(model_response))
            conversation.extend(deepcopy(tool_responses))

        except AuthenticationError:
            return save_assistant_response(conversation, "Invalid API Key! Check the API key.")

        except PermissionDeniedError:
            return save_assistant_response(conversation, "Access Denied! Check the access permission.")

        except RateLimitError:
            return save_assistant_response(conversation, "Rate Limit Exceeded! Retry after waiting some time.")

        except BadRequestError:
            return save_assistant_response(conversation, "Invalid request parameter or payload! Check and provide valid request.")

        except NotFoundError:
            return save_assistant_response(conversation, "Incorrect endpoint or Model name! Check the endpoint/model configurations.")

        except APITimeoutError:
            return save_assistant_response(conversation, "Request Timeout! Retry again.")

        except APIConnectionError:
            return save_assistant_response(conversation, "Connection Issue! Check the API and network configurations and Retry later.")

        except InternalServerError:
            return save_assistant_response(conversation, "Error occurred in Server! Retry later.")

        except UnprocessableEntityError:
            return save_assistant_response(conversation, "Some unexpected format error occurred. Retry later.")
            
        except Exception:
            logging.exception("Unexpected error during LLM interaction.")
            return save_assistant_response(conversation, "Unexpected error occured at API client! Retry later.")

        
    return save_assistant_response(conversation, response)

def save_assistant_response(conversation, response):
    conversation.append({
        "role": "assistant",
        "content": response
    })
    return response
