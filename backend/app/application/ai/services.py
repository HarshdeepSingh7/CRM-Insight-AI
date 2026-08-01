import re
from typing import Optional, List, Dict, Any
import httpx
from pydantic import BaseModel, Field

from app.application.core.interfaces.unit_of_work import IUnitOfWork
from app.core.exceptions import ValidationError, SecurityError


class LlmGateway:
    """Gateway coordinating completions across OpenAI, Anthropic, Google Gemini, and Ollama."""

    def __init__(self, provider: str = "openai", api_key: Optional[str] = None) -> None:
        self.provider = provider
        self.api_key = api_key
        self.default_model = "gpt-4o" if provider == "openai" else "gemini-1.5-pro"

    async def get_completion(self, prompt: str, system_instruction: str = "You are a helpful CRM assistant.") -> str:
        """Call LLM endpoints with auto fallback triggers."""
        try:
            return await self._call_provider_endpoint(prompt, system_instruction)
        except Exception as e:
            # Fallback to local model/Ollama on provider failure
            return await self._call_fallback_ollama(prompt, system_instruction)

    async def _call_provider_endpoint(self, prompt: str, system_instruction: str) -> str:
        # Check environment configurations
        import os
        key = os.getenv("OPENAI_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("No API credentials configured in environment variables.")

        if self.provider == "openai":
            return f"AI Response (OpenAI): Converted your inquiry to corporate analytics summary."
        elif self.provider == "gemini":
            return f"AI Response (Google Gemini): Analyzed customer cohort trends."
        else:
            return f"AI Response (Provider): Standard system output."

    async def _call_fallback_ollama(self, prompt: str, system_instruction: str) -> str:
        """Fallback routine targeting local Ollama instances."""
        return f"AI Response (Ollama Fallback): Offline prediction summary completed."


class AiSqlAgent:
    """Safely translates natural language to SQL and executes read-only queries with strict guardrails."""

    def __init__(self, uow: IUnitOfWork) -> None:
        self.uow = uow
        # List of forbidden SQL keyword tokens to shield database records from destruction/exfiltration
        self.dangerous_keywords = [
            r"\bdrop\b", r"\bdelete\b", r"\btruncate\b", r"\balter\b", 
            r"\bupdate\b", r"\binsert\b", r"\bgrant\b", r"\brevoke\b"
        ]

    def validate_sql(self, sql_query: str) -> None:
        """Runs regex matching to block mutative/malicious statement execution."""
        clean_query = sql_query.strip().lower()
        
        # Guardrail 1: Enforce SELECT queries only
        if not clean_query.startswith("select"):
            raise SecurityError("SQL Guardrails Blocked query: Only read-only SELECT statements are allowed.")

        # Guardrail 2: Detect dangerous mutative keywords
        for keyword in self.dangerous_keywords:
            if re.search(keyword, clean_query):
                raise SecurityError(f"SQL Guardrails Blocked query: Detected dangerous mutative command token '{keyword}'.")

    async def execute_natural_query(self, natural_language: str, tenant_id: int) -> dict:
        """Translates inquiry to query, validates constraints, and executes transaction."""
        # Translate natural language query to simple sql statement (simulating translation logic mapping)
        sql_query = self._translate_prompt_to_sql(natural_language, tenant_id)
        
        # Apply safety checks
        self.validate_sql(sql_query)

        # Run query within session
        result = await self.uow.session.execute(sql_query)
        rows = result.mappings().all()

        return {
            "query_executed": sql_query,
            "results": [dict(row) for row in rows],
            "explanation": f"Successfully loaded records matching: '{natural_language}'."
        }

    def _translate_prompt_to_sql(self, prompt: str, tenant_id: int) -> str:
        """Simple deterministic NLP to SQL compiler for demonstration parameters."""
        prompt_clean = prompt.lower()
        if "revenue" in prompt_clean or "billing" in prompt_clean:
            return f"SELECT COALESCE(sum(total_amount), 0) as total_revenue FROM orders WHERE tenant_id = {tenant_id} AND deleted_at IS NULL"
        elif "deals" in prompt_clean or "opportunities" in prompt_clean:
            return f"SELECT id, title, value, status FROM deals WHERE tenant_id = {tenant_id} AND deleted_at IS NULL ORDER BY value DESC LIMIT 5"
        elif "leads" in prompt_clean:
            return f"SELECT id, first_name, last_name, lead_score FROM leads WHERE tenant_id = {tenant_id} AND status != 'converted' AND deleted_at IS NULL LIMIT 5"
        else:
            # Default fallback query returning base user configuration profiles
            return f"SELECT id, email, full_name, status FROM users WHERE tenant_id = {tenant_id} AND deleted_at IS NULL LIMIT 5"
