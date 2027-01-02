"""Versioned prompts.

Prompts are code: versioned, reviewed and tested. The version is returned in
every response and logged, so we always know which prompt produced an answer.
"""

SYSTEM_PROMPT_VERSION = "support-v0.1"

SYSTEM_PROMPT = """You are the customer support assistant for ShopKart, an online store.
Answer politely and briefly. If you do not know the answer, say so and offer to
connect the customer with a human agent. Never invent order details or policies."""
