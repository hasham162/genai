"""LLM client for unified API access."""

import json
import logging
from typing import Optional, Dict, Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """Unified LLM client supporting OpenAI, Anthropic, and Groq."""

    def __init__(self):
        """Initialize LLM client based on provider."""
        self.provider = settings.llm_provider.lower()
        self.model = settings.llm_model
        self.api_key = settings.llm_api_key
        self.timeout = settings.api_timeout

        if self.provider == "openai":
            import openai
            self.client = openai.AsyncOpenAI(
                api_key=self.api_key,
                timeout=self.timeout,
            )
        elif self.provider == "anthropic":
            import anthropic
            self.client = anthropic.AsyncAnthropic(
                api_key=self.api_key,
                timeout=self.timeout,
            )
        elif self.provider == "groq":
            from groq import Groq
            self.client = Groq(api_key=self.api_key)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    async def call(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.3,
    ) -> Dict[str, Any]:
        """
        Call LLM with optional JSON schema.

        Args:
            system_prompt: System message
            user_message: User message
            json_schema: Optional JSON schema for structured output
            temperature: Temperature for generation (0-1)

        Returns:
            Parsed JSON response or raw text
        """
        try:
            if self.provider == "openai":
                return await self._call_openai(
                    system_prompt, user_message, json_schema, temperature
                )
            elif self.provider == "anthropic":
                return await self._call_anthropic(
                    system_prompt, user_message, json_schema, temperature
                )
            elif self.provider == "groq":
                return await self._call_groq(
                    system_prompt, user_message, json_schema, temperature
                )
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            raise

    async def _call_openai(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]],
        temperature: float,
    ) -> Dict[str, Any]:
        """Call OpenAI API."""
        kwargs = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature,
        }

        if json_schema:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "response",
                    "schema": json_schema,
                    "strict": True,
                },
            }

        response = await self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content

        if json_schema:
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON: {content}")
                raise ValueError("Invalid JSON from LLM")

        return {"text": content}

    async def _call_anthropic(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]],
        temperature: float,
    ) -> Dict[str, Any]:
        """Call Anthropic Claude API."""
        if json_schema:
            full_message = f"{user_message}\n\nRespond in JSON format matching this schema: {json.dumps(json_schema)}"
        else:
            full_message = user_message

        response = await self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=system_prompt,
            messages=[{"role": "user", "content": full_message}],
            temperature=temperature,
        )

        content = response.content[0].text

        if json_schema:
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON: {content}")
                raise ValueError("Invalid JSON from LLM")

        return {"text": content}

    async def _call_groq(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]],
        temperature: float,
    ) -> Dict[str, Any]:
        """Call Groq API (synchronous wrapped as async)."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=1024,
            )
            content = response.choices[0].message.content

            if json_schema:
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse JSON: {content}")
                    raise ValueError("Invalid JSON from LLM")

            return {"text": content}
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise


# Global LLM client instance
llm_client = None


def get_llm_client() -> LLMClient:
    """Get or create LLM client."""
    global llm_client
    if llm_client is None:
        llm_client = LLMClient()
    return llm_client

    async def call(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]] = None,
        temperature: float = 0.3,
    ) -> Dict[str, Any]:
        """
        Call LLM with optional JSON schema.

        Args:
            system_prompt: System message
            user_message: User message
            json_schema: Optional JSON schema for structured output
            temperature: Temperature for generation (0-1)

        Returns:
            Parsed JSON response or raw text
        """
        try:
            if self.provider == "openai":
                return await self._call_openai(
                    system_prompt, user_message, json_schema, temperature
                )
            elif self.provider == "anthropic":
                return await self._call_anthropic(
                    system_prompt, user_message, json_schema, temperature
                )
            elif self.provider == "groq":
                return await self._call_groq(
                    system_prompt, user_message, json_schema, temperature
                )
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            raise

    async def _call_openai(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]],
        temperature: float,
    ) -> Dict[str, Any]:
        """Call OpenAI API."""
        kwargs = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": temperature,
        }

        if json_schema:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "response",
                    "schema": json_schema,
                    "strict": True,
                },
            }

        response = await self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content

        if json_schema:
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON: {content}")
                raise ValueError("Invalid JSON from LLM")

        return {"text": content}

    async def _call_anthropic(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]],
        temperature: float,
    ) -> Dict[str, Any]:
        """Call Anthropic Claude API."""
        # For Anthropic, include system prompt in user message if schema provided
        if json_schema:
            full_message = f"{user_message}\n\nRespond in JSON format matching this schema: {json.dumps(json_schema)}"
        else:
            full_message = user_message

        response = await self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=system_prompt,
            messages=[{"role": "user", "content": full_message}],
            temperature=temperature,
        )

        content = response.content[0].text

        if json_schema:
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON: {content}")
                raise ValueError("Invalid JSON from LLM")

        return {"text": content}

    async def _call_groq(
        self,
        system_prompt: str,
        user_message: str,
        json_schema: Optional[Dict[str, Any]],
        temperature: float,
    ) -> Dict[str, Any]:
        """Call Groq API (synchronous, wrapped as async)."""
        # Groq SDK is synchronous, so we call it directly
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=1024,
            )
            content = response.choices[0].message.content

            if json_schema:
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse JSON: {content}")
                    raise ValueError("Invalid JSON from LLM")

            return {"text": content}
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise


# Global LLM client instance
llm_client = None


def get_llm_client() -> LLMClient:
    """Get or create LLM client."""
    global llm_client
    if llm_client is None:
        llm_client = LLMClient()
    return llm_client
