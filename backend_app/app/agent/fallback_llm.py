"""A safe, local response when the configured cloud LLM cannot be reached.

This fallback deliberately never calls billing, inventory, or customer tools.
Those actions need the configured LLM to understand the request accurately; a
made-up answer would be worse than an explicit, useful status message.
"""

from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from uuid import uuid4

from livekit.agents import llm
from livekit.agents.types import DEFAULT_API_CONNECT_OPTIONS, NOT_GIVEN, APIConnectOptions, NotGivenOr


FallbackResponseCallback = Callable[[str], Awaitable[None] | None]


class LocalAvailabilityLLM(llm.LLM):
    """Return a clear Hindi-friendly response if the cloud LLM is unavailable."""

    def __init__(self, on_response: FallbackResponseCallback | None = None) -> None:
        super().__init__()
        self._on_response = on_response

    @property
    def model(self) -> str:
        return "local-availability-response"

    @property
    def provider(self) -> str:
        return "vyamit"

    def chat(
        self,
        *,
        chat_ctx: llm.ChatContext,
        tools: list[llm.Tool] | None = None,
        conn_options: APIConnectOptions = DEFAULT_API_CONNECT_OPTIONS,
        parallel_tool_calls: NotGivenOr[bool] = NOT_GIVEN,
        tool_choice: NotGivenOr[llm.ToolChoice] = NOT_GIVEN,
        extra_kwargs: NotGivenOr[dict[str, object]] = NOT_GIVEN,
    ) -> llm.LLMStream:
        del parallel_tool_calls, tool_choice, extra_kwargs
        return _LocalAvailabilityStream(
            self,
            chat_ctx=chat_ctx,
            tools=tools or [],
            conn_options=conn_options,
            on_response=self._on_response,
        )


class _LocalAvailabilityStream(llm.LLMStream):
    def __init__(
        self,
        llm_instance: LocalAvailabilityLLM,
        *,
        chat_ctx: llm.ChatContext,
        tools: list[llm.Tool],
        conn_options: APIConnectOptions,
        on_response: FallbackResponseCallback | None,
    ) -> None:
        super().__init__(llm_instance, chat_ctx=chat_ctx, tools=tools, conn_options=conn_options)
        self._on_response = on_response

    async def _run(self) -> None:
        response = (
            "Maaf kijiye, AI service abhi available nahi hai. "
            "Sahi inventory price ke saath bill banane ke liye Offline Bill mode use karein."
        )
        if self._on_response is not None:
            callback_result = self._on_response(response)
            if inspect.isawaitable(callback_result):
                await callback_result

        self._event_ch.send_nowait(
            llm.ChatChunk(
                id=uuid4().hex,
                delta=llm.ChoiceDelta(role="assistant", content=response),
            )
        )
