# import json
# from typing import Any


# def parse_llm_response(
#     raw_response: str | dict[str, Any],
#     *,
#     include_reasoning: bool = False,
# ) -> dict[str, Any]:
#     """Parse an OpenAI-style chat completion response into a clean dictionary."""
#     if isinstance(raw_response, str):
#         # Strip trailing characters like '%' if pasted from a CLI tool
#         cleaned = raw_response.strip().rstrip("%").strip()
#         try:
#             data = json.loads(cleaned)
#         except json.JSONDecodeError as exc:
#             raise ValueError(f"Invalid JSON response: {exc}") from exc
#     elif isinstance(raw_response, dict):
#         data = raw_response
#     else:
#         raise TypeError("raw_response must be a JSON string or dict")

#     choices = data.get("choices") or []
#     first_choice = choices[0] if choices else {}
#     message = first_choice.get("message") or {}

#     content = (message.get("content") or "").strip()
#     reasoning = (message.get("reasoning_content") or "").strip()
#     usage = data.get("usage") or {}

#     result: dict[str, Any] = {
#         "reply": content,
#         "model": data.get("model"),
#         "finish_reason": first_choice.get("finish_reason"),
#         "tokens": {
#             "prompt": usage.get("prompt_tokens"),
#             "completion": usage.get("completion_tokens"),
#             "total": usage.get("total_tokens"),
#         },
#     }

#     if include_reasoning and reasoning:
#         result["reasoning"] = reasoning

#     return result

import json
import re
from typing import Any


def _extract_json_object(text: str) -> str:
    """Clean common wrappers like ```json fences or surrounding text."""
    cleaned = text.strip().rstrip("%").strip()

    # Strip ```json ... ``` or ``` ... ``` fences if present
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    # If extra text exists outside {...}, slice from first '{' to last '}'
    if not cleaned.startswith("{"):
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]

    return cleaned


def _clean_text(value: str | None) -> str:
    """Normalize raw control characters that local models sometimes emit."""
    if not value:
        return ""
    return value.replace("\r\n", "\n").replace("\r", "\n").strip()


def parse_llm_response(
    raw_response: str | dict[str, Any],
    *,
    include_reasoning: bool = False,
) -> dict[str, Any]:
    """Parse an OpenAI-style chat completion response (or common variants)."""
    if isinstance(raw_response, str):
        cleaned = _extract_json_object(raw_response)
        try:
            # strict=False allows unescaped newlines/control chars inside JSON strings
            data = json.loads(cleaned, strict=False)
        except json.JSONDecodeError as exc:
            preview = raw_response[:200].replace("\n", "\\n")
            raise ValueError(f"Invalid JSON ({exc}). Preview: {preview!r}") from exc
    elif isinstance(raw_response, dict):
        data = raw_response
    else:
        raise TypeError("raw_response must be a JSON string or dict")

    if isinstance(data.get("error"), dict):
        err_msg = data["error"].get("message") or str(data["error"])
        raise RuntimeError(f"API error in response: {err_msg}")

    choices = data.get("choices") or []
    first_choice = choices[0] if choices and isinstance(choices[0], dict) else {}
    message = first_choice.get("message") or {}

    if not message and isinstance(data.get("message"), dict):
        message = data["message"]

    content = _clean_text(message.get("content"))
    reasoning = _clean_text(message.get("reasoning_content"))
    usage = data.get("usage") or {}

    result: dict[str, Any] = {
        "reply": content,
        "model": data.get("model"),
        "finish_reason": first_choice.get("finish_reason"),
        "tokens": {
            "prompt": usage.get("prompt_tokens"),
            "completion": usage.get("completion_tokens"),
            "total": usage.get("total_tokens"),
        },
    }

    if include_reasoning and reasoning:
        result["reasoning"] = reasoning

    return result

sample_json = r""" {"choices":[{"finish_reason":"stop","index":0,"message":{"role":"assistant","content":"Here is the core difference between **LangChain** and **LangGraph**, broken down by their architecture, and a guide on how to choose between them based on your specific problem.\n\n---\n\n### 1. The Core Difference: Toolkit vs. Orchestration\n\nThe most important thing to understand is that **LangGraph is built on top of LangChain.** They are not competitors; they are layers of the same ecosystem.\n\n*   **LangChain** is the **Toolbox**. It provides the components: LLM wrappers, Vector DBs, Tools, Prompts, and Memory. It was originally designed for linear chains of logic (A calls B, B calls C).\n*   **LangGraph** is the **Blueprint**. It is an orchestration engine designed to manage complex, stateful logic. It allows you to create cycles, loops, and human-in-the-loop interactions that LangChain's standard linear chains cannot handle efficiently.\n\n#### The Analogy\n*   **LangChain** is like giving you a set of **Legos** (LLMs, Tools, Memory). You can build cool things, but they are mostly straight lines.\n*   **LangGraph** is like giving you the **architectural software** to design a maze or a building with floors, rooms, and elevators. It tells the Legos *how* to connect to form a complex structure.\n\n---\n\n### 2. Technical Comparison\n\n| Feature | LangChain (Standard) | LangGraph |\n| :--- | :--- | :--- |\n| **Primary Goal** | Rapid prototyping, data integration, simple LLM chains. | Complex orchestration, stateful agents, production-ready logic. |\n| **Control Flow** | **Linear** (Sequential). Step A $\\rightarrow$ Step B $\\rightarrow$ Step C. | **Graph-based** (Cyclic). Step A $\\rightarrow$ Step B $\\rightarrow$ **Loop back to A** if needed. |\n| **State Management** | Memory is often transient or simple chat history. | **Stateful State Machine.** Every node updates a global state dictionary that persists across loops. |\n| **Error Handling** | Hard to retry or redirect steps once an error occurs. | **Built-in Retry & Recovery.** You can easily route a failed node back to the beginning or a specific step. |\n| **Concurrency** | Generally single-threaded flow. | Can support parallel execution of nodes (e.g., search docs AND call calculator simultaneously). |\n| **Human-in-the-Loop** | Difficult to pause and wait for user input mid-workflow. | **Native Support.** You can create a `HumanNode` to pause the graph until a user approves. |\n\n---\n\n### 3. Decision Matrix: When to use which?\n\nHere is how to choose based on the **problem you are trying to solve.**\n\n#### 🟢 Use LangChain (Standard Chains/LCEL) IF:\n*   **The Problem is Simple:** You need a basic Q&A bot or a summarizer.\n*   **Linear Workflow:** The process is strictly sequential (e.g., \"Search DB $\\rightarrow$ Send to LLM $\\rightarrow$ Reply\").\n*   **Prototyping:** You need to move fast and test an idea without worrying about complex logic.\n*   **Memory is Simple:** You don't need the bot to remember specific state variables across multiple complex decision loops, just chat history.\n*   **Single Agent:** You are not planning for multiple specialized AI agents to talk to each other in a complex way.\n\n> **Example Use Cases:**\n> *   Customer Support Q&A Bot.\n> *   Summarizing a PDF.\n> *   Extracting data from emails.\n> *   Basic RAG (Retrieval Augmented Generation).\n\n#### 🔴 Use LangGraph IF:\n*   **The Problem is Complex:** You have non-linear logic where the path depends on previous steps.\n*   **Cycles/Loops Required:** The AI needs to try a plan, see it failed, and **try again** with different parameters (Self-Correction).\n*   **Multi-Agent Collaboration:** You need \"Writer Agent\" to talk to \"Editor Agent,\" who talks back to \"Writer Agent\" until the article is perfect.\n*   **Human-in-the-Loop:** You want the AI to generate a draft, pause and wait for a manager to approve/reject, and then continue based on feedback.\n*   **Production Reliability:** You need robust error handling where the system can catch a crash and reroute to a fallback node automatically.\n\n> **Example Use Cases:**\n> *   Autonomous Agents that plan their own workflow.\n> *   Complex Data Processing Pipelines (e.g., clean data $\\rightarrow$ validate $\\rightarrow$ if invalid $\\rightarrow$ fix $\\rightarrow$ store).\n> *   Multi-turn workflows requiring user confirmation at specific checkpoints.\n> *   Agents that need to maintain context across long-running sessions with state changes.\n\n---\n\n### 4. Code Comparison (Conceptual)\n\nTo visualize the difference, look at how the logic is written.\n\n#### LangChain (Linear)\n*Typically using LCEL (LangChain Expression Language)*\n```python\n# You build a straight line. If step 2 fails, the whole chain stops.\nchain = (\n    load_documents() \n    | question_prompt() \n    | llm() \n    | answer_prompt() \n)\n```\n\n#### LangGraph (Graph/Stateful)\n*You define Nodes and Edges. You can loop back.*\n```python\n# You define a state graph.\nworkflow = StateGraph(State)\nworkflow.add_node(\"search\", search_docs)\nworkflow.add_node(\"write\", write_report)\nworkflow.add_node(\"review\", human_review)\n\n# Create a cycle: If review fails, go back to search\nworkflow.add_edge(\"write\", \"review\")\nworkflow.add_edge(\"review\", \"search\") # Loop back if needed\nworkflow.add_edge(\"review\", \"end\")   # Or finish\n```\n\n---\n\n### 5. Summary Recommendation\n\n1.  **Start with LangChain (LCEL):** Do not try to use LangGraph immediately. LangChain's linear chaining is fast and works for 80% of use cases.\n2.  **Migrate to LangGraph:** As soon as you hit a wall where your app needs to:\n    *   Loop back to fix an error.\n    *   Wait for human approval.\n    *   Coordinate 3+ agents talking to each other.\n    *   Maintain a complex state dictionary across steps.\n    *   **Then**, build that specific workflow using LangGraph.\n\n**The \"Golden Rule\":** Use LangChain for the **components** (LLM, Vector Store, Tools) and use LangGraph for the **logic** (Control Flow, State, Cycles).","reasoning_content":"Here's a thinking process that leads to the comparison between LangChain and LangGraph:\n\n1.  **Deconstruct the Request:**\n    *   **Subjects:** LangChain, LangGraph.\n    *   **Core Question:** What is the core difference between them?\n    *   **Usage Context:** How to decide which one to use based on the specific problem (use case).\n\n2.  **Initial Knowledge Retrieval & Clarification:**\n    *   *LangChain:* It's the broader framework. Originally focused on chaining LLM calls, data connectors (tools), memory, and prompts. It evolved into an ecosystem. It's often used for linear workflows or simple agent patterns.\n    *   *LangGraph:* It's a *library* built *on top* of LangChain. It specifically addresses the limitations of linear chains by allowing cyclic, stateful, and multi-agent workflows. It introduces the concept of \"nodes\" and \"edges\" (state graphs).\n    *   *Correction/Nuance:* LangGraph is actually a separate package now, though historically closely tied. It's often described as \"LangChain for stateful, multi-agent applications.\"\n    *   *Key Distinction:* LangChain = General toolkit (LLM wrappers, tools, memory). LangGraph = Orchestration engine for complex logic (loops, state, human-in-the-loop).\n\n3.  **Structure the Answer:**\n    *   **Executive Summary:** High-level distinction (Toolbox vs. Blueprint).\n    *   **Core Differences:** Technical comparison (Architecture, State, Control Flow).\n    *   **Visual Metaphor:** Analogy to make it stick (Legos vs. Blueprint).\n    *   **When to Use Which (Decision Matrix):** Specific scenarios for each.\n    *   **Code Snippet Comparison:** Show the difference in practice (Linear vs. Cyclic).\n    *   **Conclusion/Recommendation:** Summary advice.\n\n4.  **Drafting the Content - Section by Section:**\n\n    *   *Introduction:* Define both briefly. LangChain is the ecosystem; LangGraph is the orchestration engine within it.\n    *   *Core Difference:*\n        *   LangChain: Focus on *components* (LLM, Memory, Tools).\n        *   LangGraph: Focus on *control flow* (State, Cycles, Concurrency).\n    *   *Technical Deep Dive:*\n        *   *State:* LangChain uses memory objects (simple). LangGraph uses a persistent state graph (dict-like, passed through nodes).\n        *   *Flow:* LangChain is mostly linear (Chain -> Chain). LangGraph supports cycles (loops, self-correction).\n        *   *Agents:* LangChain agents are often predefined. LangGraph agents are programmable state machines.\n    *   *Analogy:*\n        *   LangChain = Buying bricks, cement, and sand.\n        *   LangGraph = The architectural blueprint telling you where to put the walls and how the traffic flows.\n    *   *Decision Matrix (The \"Where to Use\" part):*\n        *   Use LangChain (without Graph) if: Simple RAG, basic Q&A, single-step tools, prototyping.\n        *   Use LangGraph if: Complex workflows, multi-step planning, human-in-the-loop, memory needs to persist across complex logic, error recovery loops.\n    *   *Code Example:* Need a simple contrast.\n        *   LangChain: `chain = llm | prompt | output`.\n        *   LangGraph: Define nodes -> Define graph (edges) -> Compile state.\n    *   *Relationship:* Mention that LangChain supports LangGraph. You use LangGraph *as part* of the LangChain ecosystem.\n\n5.  **Refining the Comparison (Self-Correction/Verification):**\n    *   *Wait, is LangGraph just a library?* Yes, it's `langgraph`.\n    *   *Is LangChain deprecated?* No. It's still the foundational library. LangGraph is the \"next-gen\" orchestration.\n    *   *Common Confusion:* Many people think LangGraph replaces LangChain. It doesn't. They work together. LangGraph *uses* LangChain components (LLMs, Tools).\n    *   *Emphasis:* Make sure to highlight *State* and *Cycles* as the differentiators.\n\n6.  **Finalizing the Output:**\n    *   Use clear headings.\n    *   Use bold text for key terms.\n    *   Ensure the \"Problem-Based Decision\" section is prominent, as that's what the user explicitly asked for.\n    *   Add a \"Hybrid\" note (you can use LCEL in LangGraph).\n\n7.  **Final Review against constraints:**\n    *   Did I answer the core difference? Yes.\n    *   Did I answer the usage basis? Yes.\n    *   Is it clear? Yes.\n\n**(Self-Correction during drafting):** I should clarify that LangChain has \"Sequential Chaining\" (LCEL) which is linear. LangGraph extends this. So the distinction isn't just LangChain vs LangGraph, but \"Linear LCEL\" vs \"Graph State\". I will make this distinction clear.\n\n8.  **Final Polish:** Check tone (informative, professional). Ensure code snippets are conceptual but accurate. (Proceed to generate response).\n"}}],"created":1796307680,"model":"Qwen_Qwen3.5-9B_q4_k_m.gguf","object":"chat.completion","id":"chatcmpl-pJ0ZOr9UWcSL0YQBsz0CvgZiGQcrDxNK","system_fingerprint":"b11382-11fe02151","usage":{"completion_tokens":2590,"prompt_tokens":38,"total_tokens":2628,"prompt_tokens_details":{"cached_tokens":0}},"timings":{"cache_n":0,"prompt_n":38,"prompt_ms":447.084,"prompt_per_token_ms":11.765368421052631,"prompt_per_second":84.99521342745435,"predicted_n":2590,"predicted_ms":23710.926,"predicted_per_token_ms":9.158333719582851,"predicted_per_second":109.1901682793831}}%  """

parsed = parse_llm_response(sample_json)

print(parsed["reply"])
# -> Hello! How can I help you today?

print(f"Model: {parsed['model']} | Tokens: {parsed['tokens']['total']}")
# -> Model: Qwen_Qwen3.5-9B_q4_k_m.gguf | Tokens: 308