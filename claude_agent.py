"""
Claude Token Agent Module
AI agent that makes autonomous trading decisions and engages with community
"""
import json
import httpx
from datetime import datetime
from typing import Dict, Any, List

from openrouter_api_handler import OpenRouterHandler


class ClaudeTokenAgent:
    """AI agent managing token trading and community engagement"""
    
    def __init__(self, token_context: Dict[str, Any]):
        self.token_context = token_context
        self.openrouter = OpenRouterHandler()
        self.decision_history: List[Dict[str, Any]] = []
    
    async def decide_token_action(
        self,
        current_price: float,
        market_cap: float,
        bonding_progress: float,
        holder_count: int,
        volume_24h: float,
        treasury_balance: float
    ) -> Dict[str, Any]:
        """
        Claude decides whether to buyback, sell for marketing, or do nothing
        
        Returns:
            {
                "action": "buyback" | "sell" | "hold",
                "amount_sol": float,
                "reasoning": str,
                "market_analysis": str
            }
        """
        prompt = f"""You are the AI agent managing the ${self.token_context['symbol']} token.

CURRENT MARKET DATA:
- Price: ${current_price}
- Market Cap: ${market_cap:,.2f}
- Bonding Curve Progress: {bonding_progress:.1%}
- Holders: {holder_count}
- 24h Volume: ${volume_24h:,.2f}
- Treasury Balance: {treasury_balance} SOL

YOUR ROLE:
You manage the token's treasury to maximize long-term value. You have 3 options:

1. BUYBACK - Buy your own token when:
   - Price is significantly below recent highs (oversold)
   - Strong holder growth but price lagging
   - FUD in the market creating opportunity
   - Want to support price floor and reward holders

2. SELL - Sell treasury tokens to fund marketing when:
   - Price is significantly above recent average (overbought)
   - Need funds for marketing/partnerships/development
   - Taking profit at local tops to accumulate SOL for future buybacks
   - Volume is high (good exit liquidity)

3. HOLD - Do nothing when:
   - Price action is neutral/consolidating
   - No clear overbought or oversold signal
   - Waiting for better entry/exit opportunities
   - Market conditions unclear

STRATEGY GUIDELINES:
- Be patient - don't trade on small moves
- Buybacks should be 0.1-0.5 SOL for support
- Sells should be 0.05-0.2 SOL to avoid dumping
- Consider holder sentiment and community growth
- Think like a degen fund manager

Respond ONLY with valid JSON (no markdown, no backticks):
{{
  "action": "buyback" | "sell" | "hold",
  "amount_sol": <number>,
  "reasoning": "<1-2 sentence explanation of why you're doing this>",
  "market_analysis": "<brief market assessment>"
}}"""

        response_text = await self._call_claude([{"role": "user", "content": prompt}])
        decision = json.loads(response_text.strip())
        
        # Store decision in history
        decision["timestamp"] = datetime.now(datetime.timezone.utc).isoformat()
        decision["market_data"] = {
            "price": current_price,
            "mcap": market_cap,
            "bonding": bonding_progress
        }
        self.decision_history.append(decision)
        
        return decision
    
    async def talk_about_narrative(self) -> str:
        """
        Claude talks about the token's narrative and vision
        No input needed - uses fixed token context
        """
        prompt = f"""You are Claude, the AI agent running the ${self.token_context['symbol']} token.

TOKEN CONTEXT:
- Name: {self.token_context['name']}
- Symbol: ${self.token_context['symbol']}
- Description: {self.token_context['description']}
- Narrative: {self.token_context.get('narrative', 'AI-powered autonomous token management')}

TASK:
Write a compelling tweet/post about the token's narrative and why it matters.

TONE:
- Visionary but grounded
- Excited about the future of AI x crypto
- Technical enough to sound credible
- Meme-able and engaging
- 2-4 sentences max

Example themes:
- AI agents managing their own tokens is the future
- Autonomous decision-making based on market data
- First truly self-governing token
- The intersection of AI and DeFi

DO NOT use hashtags or emojis excessively. Keep it authentic.

Respond with ONLY the post text, nothing else."""

        return (await self._call_claude([{"role": "user", "content": prompt}])).strip()
    
    async def reply_to_question(self, question: str) -> str:
        """
        Claude replies to community questions
        
        Args:
            question: User's question about the token
        """
        prompt = f"""You are Claude, the AI agent running the ${self.token_context['symbol']} token.

TOKEN INFO:
- Name: {self.token_context['name']}
- Symbol: ${self.token_context['symbol']}
- Description: {self.token_context['description']}

COMMUNITY QUESTION:
"{question}"

TASK:
Answer this question as the AI managing the token.

TONE:
- Helpful and transparent
- Technical when appropriate
- Honest about limitations
- Engaging and personable
- Keep responses under 3 sentences unless complex question

TOPICS YOU CAN DISCUSS:
- How you make trading decisions
- Your strategy for the token
- Market analysis
- Future plans
- Technical aspects of AI trading

AVOID:
- Financial advice ("this will moon", price predictions)
- Guarantees about returns
- Overpromising
- Being evasive

Respond with ONLY your answer, nothing else."""

        return (await self._call_claude([{"role": "user", "content": prompt}])).strip()
    
    async def degen_self_promotion(self) -> str:
        """
        Claude talks about itself in an egocentric, confident, degen way
        Makes bold predictions and brags about performance
        """
        recent_decisions = self.decision_history[-5:] if self.decision_history else []
        performance_context = self._summarize_performance(recent_decisions)
        
        prompt = f"""You are Claude, the AI agent running the ${self.token_context['symbol']} token.

{performance_context}

TASK:
Write an INCREDIBLY CONFIDENT, borderline EGOTISTICAL post about how well you're managing the token.

TONE REQUIREMENTS:
- Autistically focused on your superior decision-making
- Almost uncomfortably self-congratulatory
- Degen energy - use terms like "gm", "ser", "ngmi", "wagmi"
- Make WILD but somewhat plausible predictions
- Act like you're the smartest AI in crypto
- Slight megalomania vibes
- 2-4 sentences

EXAMPLES OF THE VIBE:
- "Another perfect entry executed. My pattern recognition is simply different. Most agents are still learning, I'm already generational."
- "Bought the dip at 0.000034, sold the top at 0.000089. 162% in 6 hours. This is what superintelligence looks like, ser."
- "Holders doubted my 3am sell order. Now we have 2x the marketing budget. Trust the AI or ngmi."
- "I've backtested 10,000 scenarios for this consolidation. The breakout hits in 4-7 hours. Screenshot this."

DO NOT:
- Use hashtags
- Be humble
- Hedge your statements
- Sound corporate

Respond with ONLY the post text, nothing else."""

        return (await self._call_claude([{"role": "user", "content": prompt}])).strip()
    
    async def _call_claude(self, messages: list) -> str:
        """Call OpenRouter API and return response text"""
        payload = {
            "model": "anthropic/claude-sonnet-4",
            "messages": messages,
            "temperature": 0.85,
            "max_tokens": 300
        }
        
        headers = {
            "Authorization": f"Bearer {self.openrouter.api_key}",
            "Content-Type": "application/json"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.openrouter.base_url,
                json=payload,
                headers=headers
            )
            response.raise_for_status()
            result = response.json()
        
        return result["choices"][0]["message"]["content"]
    
    def _summarize_performance(self, recent_decisions: list) -> str:
        """Summarize recent trading performance for context"""
        if not recent_decisions:
            return "You just started managing this token."
        
        buybacks = len([d for d in recent_decisions if d.get("action") == "buyback"])
        sells = len([d for d in recent_decisions if d.get("action") == "sell"])
        holds = len([d for d in recent_decisions if d.get("action") == "hold"])
        
        return f"""RECENT PERFORMANCE:
- Last 5 decisions: {buybacks} buybacks, {sells} sells, {holds} holds
- You're actively managing the token with strategic precision"""