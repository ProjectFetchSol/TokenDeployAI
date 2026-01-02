"""
Runtime Loops Module
Background tasks for autonomous trading and promotion
"""
import asyncio
from typing import Dict, Any

from claude_token_agent import ClaudeTokenAgent
from pumpfun_api_handler import PumpFunHandler


def normalize_pumpfun_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize Pump.fun API data to consistent format"""
    return {
        "price": data.get("price", 0),
        "market_cap": data.get("marketCap", 0),
        "bonding_progress": data.get("bondingCurveProgress", 0),
        "holder_count": data.get("holders", 0),
        "volume_24h": data.get("volume24h", 0),
        "treasury_balance": data.get("treasuryBalanceSol", 0),
    }


async def trading_loop(
    agent: ClaudeTokenAgent,
    pumpfun: PumpFunHandler,
    mint: str,
    interval_seconds: int = 300,
):
    """
    5-minute trading loop
    Fetches market data and makes autonomous trading decisions
    """
    print("🧠 Trading loop started")
    
    while True:
        try:
            # Fetch current market data
            raw = await pumpfun.get_token_data(mint)
            snap = normalize_pumpfun_data(raw)
            
            # Get AI decision
            decision = await agent.decide_token_action(
                snap["price"],
                snap["market_cap"],
                snap["bonding_progress"],
                snap["holder_count"],
                snap["volume_24h"],
                snap["treasury_balance"],
            )
            
            # Execute decision
            if decision["action"] == "buyback" and decision["amount_sol"] > 0:
                await pumpfun.execute_buyback(mint, decision["amount_sol"])
            elif decision["action"] == "sell" and decision["amount_sol"] > 0:
                await pumpfun.execute_sell(mint, decision["amount_sol"])
            else:
                print("⏸️  HOLD")
                
        except Exception as e:
            print(f"❌ Trading loop error: {e}")
        
        await asyncio.sleep(interval_seconds)


async def promotion_loop(
    agent: ClaudeTokenAgent,
    interval_seconds: int = 1800,
):
    """
    30-minute self-promotion loop
    Generates and displays autonomous promotional content
    """
    print("📣 Promotion loop started")
    
    while True:
        try:
            post = await agent.degen_self_promotion()
            print("\n🔥 SELF PROMO 🔥")
            print(post)
        except Exception as e:
            print(f"❌ Promotion loop error: {e}")
        
        await asyncio.sleep(interval_seconds)