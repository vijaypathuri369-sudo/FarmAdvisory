from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_openai import OpenAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from retreival import retrieve_docs
import json
import re

load_dotenv()


# Connect to your document database
persistent_directory = "db/chroma_db"

# setting up ai chat model
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# Store our conversation as messages
chat_history = []


def _normalize_model_content(content):
    if isinstance(content, list):
        # Join list elements into a single string to support strip() and JSON parsing.
        normalized_parts = []
        for part in content:
            if isinstance(part, dict) and "text" in part:
                normalized_parts.append(str(part["text"]))
            else:
                normalized_parts.append(str(part))
        return "".join(normalized_parts)
    if isinstance(content, dict):
        # Gemini can return a content dict with a text field.
        if "text" in content:
            return str(content["text"])
        return json.dumps(content, ensure_ascii=False)
    return str(content)


def _extract_json_block(text):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    return match.group(0) if match else text





def ask_question(question):
    # Add user question to chat history
    chat_history.append(HumanMessage(content=question))

    # Step 1: Rephrase query and determine if retrieval is needed
    rephrase_prompt = (
        "Analyze the user's question and respond with ONLY a raw JSON object. "
        "Do not include markdown, code fences, backticks, or any extra text. "
        "The JSON must have these fields:\n"
        "- rephrased_query: A concise, standalone version of the question based on the previous conversation history\n"
        "- retrieval_is_required: Boolean (true if document retrieval would help, false only for simple greetings or courtesies)\n"
        "- response: If retrieval_is_required is false, provide a direct answer here. Otherwise, leave empty string.\n\n"
        "Set retrieval_is_required to false ONLY for: hi, hello, hey, thanks, thank you, bye, goodbye, good morning, good evening. "
        "For any agriculture, farming, crop, soil, pest, fertilizer, or informational question, set retrieval_is_required to true.\n\n"
        "Example format:\n"
        '{\"rephrased_query\": \"...\", \"retrieval_is_required\": true, \"response\": \"\"}\n'
        "or\n"
        '{\"rephrased_query\": \"...\", \"retrieval_is_required\": false, \"response\": \"...\"}'
    )
    rephrase_messages = [SystemMessage(content=rephrase_prompt)] + chat_history
    rephrase_response = model.invoke(rephrase_messages)
    
    # Parse the JSON response
    response_text = _normalize_model_content(rephrase_response.content).strip()
    # Remove markdown code blocks if present
    if response_text.startswith("```"):
        response_text = response_text.split("```")[1]
        if response_text.startswith("json"):
            response_text = response_text[4:]
        response_text = response_text.strip()
    response_text = _extract_json_block(response_text)

    try:
        parsed = json.loads(response_text)
        rephrased_query = parsed.get("rephrased_query", question)
        retrieval_is_required = parsed.get("retrieval_is_required", True)
        direct_response = parsed.get("response", "")
        
        print(f"Rephrased query: {rephrased_query}")
        print(f"Retrieval required: {retrieval_is_required}")
        
        # If retrieval is not required, return direct response
        if not retrieval_is_required and direct_response:
            print(f"Direct response (no retrieval needed)")
            chat_history.append(AIMessage(content=direct_response))
            return direct_response.strip()
        
    except json.JSONDecodeError:
        if response_text:
            # If the model answered directly, use it instead of forcing retrieval.
            chat_history.append(AIMessage(content=response_text))
            return response_text.strip()
        print("Failed to parse JSON, proceeding with retrieval")
        rephrased_query = question
        retrieval_is_required = True

    # Step 2: Retrieve relevant documents based on the rephrased query
    relevant_docs = retrieve_docs(rephrased_query)

    # Step 3: Create a system prompt that includes the retrieved documents
    system_prompt = (
        "You are an agricultural expert. Use the following documents to answer the user's question. "
        "First use the documents; if the answer is not present, use your own knowledge. "
        "Emphasise the documents you took it from, not just document number but the source as title of the document. "
        "Avoid repeating the same source; if a source is used heavily, include a single line noting the answer draws from that source.\n\n"
    )
    for i, doc in enumerate(relevant_docs, 1):
        metadata = str(doc.metadata)
        system_prompt += f"Document {i}, Metadata: {metadata}:\n{doc.page_content}\n"

    # Step 4: Generate final response using the model and chat history
    response = model.invoke([SystemMessage(content=system_prompt)] + chat_history)
    
    # Add AI response to chat history
    normalized_response = _normalize_model_content(response.content)
    chat_history.append(AIMessage(content=normalized_response))

    return normalized_response.strip()


# For Flask API usage, import this and use ask_question() in your routes