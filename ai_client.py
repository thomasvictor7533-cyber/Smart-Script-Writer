"""
Thin wrapper so the bot can call either Anthropic or OpenAI
without the rest of the code caring which one is configured.
"""
import logging
import config

logger = logging.getLogger(__name__)


async def generate_script(system_prompt: str, user_message: str) -> str:
    """Call the configured AI provider and return the generated text."""
    if config.AI_PROVIDER == "anthropic":
        return await _call_anthropic(system_prompt, user_message)
    elif config.AI_PROVIDER == "openai":
        return await _call_openai(system_prompt, user_message)
    else:
        raise ValueError(f"Unknown AI_PROVIDER: {config.AI_PROVIDER}")


async def _call_anthropic(system_prompt: str, user_message: str) -> str:
    from anthropic import AsyncAnthropic

    client = AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)
    try:
        response = await client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=config.MAX_TOKENS,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return "".join(
            block.text for block in response.content if block.type == "text"
        ).strip()
    except Exception as e:
        logger.exception("Anthropic API call failed")
        raise RuntimeError(f"AI generation failed: {e}") from e


async def _call_openai(system_prompt: str, user_message: str) -> str:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
    try:
        response = await client.chat.completions.create(
            model=config.OPENAI_MODEL,
            max_tokens=config.MAX_TOKENS,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.exception("OpenAI API call failed")
        raise RuntimeError(f"AI generation failed: {e}") from e
