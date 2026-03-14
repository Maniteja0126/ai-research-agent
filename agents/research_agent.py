from langchain.agents import create_react_agent, AgentExecutor
from langchain.prompts import PromptTemplate
import json
import ast
import re

from tools.search_tool import get_search_tool
from utils.config import (
    LLM_PROVIDER,
    GOOGLE_API_KEY, GEMINI_MODEL,
    OLLAMA_MODEL, OLLAMA_BASE_URL,
    validate_config
)
from utils.formatter import format_report, save_report

_AGENT_STOPPED_MSG = "Agent stopped due to iteration limit or time limit."


def _build_llm():
    if LLM_PROVIDER == "ollama":
        from langchain_ollama import ChatOllama
        print(f"Using Ollama — model: {OLLAMA_MODEL} (local, free)")
        return ChatOllama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=0,
            num_predict=1024,
            num_ctx=4096,
        )
    else:
        from langchain_google_genai import ChatGoogleGenerativeAI
        print(f"Using Gemini — model: {GEMINI_MODEL} (cloud)")
        return ChatGoogleGenerativeAI(
            google_api_key=GOOGLE_API_KEY,
            model=GEMINI_MODEL,
            temperature=0,
        )


class ResearchAgent:

    def __init__(self):
        validate_config()
        self.llm = _build_llm()
        self.tools = [get_search_tool()]
        self.agent_executor = self._build_agent()

    def _build_agent(self) -> AgentExecutor:
        prompt_template = PromptTemplate.from_template("""You are a research assistant. Use tools to search, then write a report.

Tools: {tools}

STRICT FORMAT — one step at a time:
Thought: <one sentence only>
Action: {tool_names}
Action Input: <search query>

After 2-3 searches, end with:
Thought: I have enough information
Final Answer: <your complete report>

Report sections required:
## Overview
## Key Facts
## Recent Developments
## Key Players
## Confidence Assessment

IMPORTANT: After your last search, you MUST write "Final Answer:" followed by the full report.
Do NOT summarize in a Thought. Put the report in Final Answer only.

Question: {input}
Thought: {agent_scratchpad}""")

        agent = create_react_agent(llm=self.llm, tools=self.tools, prompt=prompt_template)
        executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=8,
            max_execution_time=180,
            handle_parsing_errors=True,
            return_intermediate_steps=True,
        )
        return executor

    def _urls_from_items(self, items: list) -> list:
        urls = []
        for item in items:
            if isinstance(item, dict):
                url = item.get("url") or item.get("URL") or item.get("link")
                if url and url not in urls:
                    urls.append(url)
        return urls

    def _extract_urls(self, observation) -> list:
        if isinstance(observation, list):
            return self._urls_from_items(observation)
        if isinstance(observation, dict):
            return self._urls_from_items(observation.get("results", []))
        if isinstance(observation, str):
            try:
                parsed = ast.literal_eval(observation)
                if isinstance(parsed, list):
                    return self._urls_from_items(parsed)
                if isinstance(parsed, dict):
                    return self._urls_from_items(parsed.get("results", []))
            except (ValueError, SyntaxError):
                pass
            try:
                parsed = json.loads(observation)
                if isinstance(parsed, list):
                    return self._urls_from_items(parsed)
                if isinstance(parsed, dict):
                    return self._urls_from_items(parsed.get("results", []))
            except (json.JSONDecodeError, TypeError):
                pass
            found = re.findall(r"['\"]url['\"]\s*:\s*['\"]([^'\"]+)['\"]", observation)
            return list(dict.fromkeys(found))
        return []

    def _salvage_report_from_steps(self, steps: list) -> str:
        """
        Local models (qwen2.5, llama etc.) sometimes write the full report
        inside a Thought or Action log instead of under "Final Answer:".
        This happens because they don't strictly follow the ReAct format.

        This method scans ALL intermediate step logs and extracts the longest
        piece of text that looks like a real report (contains ## headings).

        Think of it like a fallback parser — if the agent wrote a great report
        but put it in the wrong place, we find it and use it anyway.
        """
        best_candidate = ""

        for action, observation in steps:

            log = getattr(action, "log", "") or ""

            if "## " in log and len(log) > len(best_candidate):
                best_candidate = log

        if best_candidate:
            match = re.search(r'(##\s+Overview)', best_candidate, re.IGNORECASE)
            if match:
                return best_candidate[match.start():]
            return best_candidate

        return "No report content could be extracted."

    def run(self, topic: str) -> str:
        sources = []
        try:
            result = self.agent_executor.invoke({"input": topic})
            raw_report = result["output"]
            steps = result.get("intermediate_steps", [])

            # Collect sources from all search steps
            for action, observation in steps:
                for url in self._extract_urls(observation):
                    if url not in sources:
                        sources.append(url)

            # -------------------------------------------------------
            # FALLBACK: if the agent hit the iteration limit, the output
            # will be the sentinel message. In that case, rescue the report
            # content from the agent's intermediate step logs — local models
            # often write the full report in a Thought block instead of
            # under "Final Answer:"
            # -------------------------------------------------------
            if _AGENT_STOPPED_MSG in raw_report:
                print("\n Agent hit iteration limit — salvaging report from steps...")
                salvaged = self._salvage_report_from_steps(steps)
                if salvaged and salvaged != "No report content could be extracted.":
                    raw_report = salvaged
                    print("Report content recovered successfully.\n")

            formatted = format_report(topic, raw_report, sources)
            filename = save_report(topic, formatted)
            print(f"\nReport saved to: {filename}")
            return formatted

        except Exception as e:
            error_msg = f"Agent failed: {str(e)}"
            print(error_msg)
            return error_msg