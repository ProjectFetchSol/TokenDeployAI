"""
Main Orchestrator
AI-powered Pump.fun token launcher with autonomous agent
"""
import os
import json
import asyncio
from dotenv import load_dotenv

from openrouter_api_handler import OpenRouterHandler
from pumpfun_api_handler import PumpFunHandler
from claude_token_agent import ClaudeTokenAgent
from runtime_loops import trading_loop, promotion_loop


async def main():
    """Main orchestrator for AI-powered Pump.fun token creation + autonomous agent"""
    
    # ======================================== 
    # CONFIGURATION
    # ======================================== 
    TESTING = False  # ⚠️ SET False TO DEPLOY FOR REAL
    # ======================================== 
    
    load_dotenv("hi.env")
    
    print("🚀 AI-Powered Pump.fun Token Launcher")
    print("=" * 50)
    
    if TESTING:
        print("⚠️  TESTING MODE - No on-chain actions")
    else:
        print("🔴 PRODUCTION MODE - LIVE DEPLOYMENT")
    
    # ------------------------------------------------
    # Initialize core services
    # ------------------------------------------------
    try:
        openrouter = OpenRouterHandler()
        
        if not TESTING:
            pumpfun = PumpFunHandler()
            print(f"📍 Deployer wallet: {pumpfun.wallet.pubkey()}")
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        return
    
    # ------------------------------------------------
    # User input → token params
    # ------------------------------------------------
    print("\n📝 Describe the token you want to create:")
    
    # REPLACE WITH YOUR NAME/SYMBOL PROMPT!
    user_prompt = "A token named test9385 with symbol being: 9382"
    
    if not user_prompt:
        print("❌ No prompt provided")
        return
    
    try:
        print("\n🤖 Generating token parameters...")
        token_params = await openrouter.generate_token_params(user_prompt)
        
        print("\n✅ Generated Token Parameters:")
        print(json.dumps(token_params, indent=2))
        
        if TESTING:
            print("\n🧪 TESTING MODE — stopping before deployment")
            return
        
        # ------------------------------------------------
        # Confirm deployment
        # ------------------------------------------------
        print("\n⚠️  WARNING: This will deploy a REAL token on Pump.fun")
        print(f"📍 Wallet: {pumpfun.wallet.pubkey()}")
        confirm = input("\n🚨 Type 'YES' to deploy: ").strip().upper()
        
        if confirm != "YES":
            print("❌ Deployment cancelled")
            return
        
        # ------------------------------------------------
        # Deploy token
        # ------------------------------------------------
        print("\n🚀 Deploying token...")
        
        # REPLACE WITH YOUR OWN IPFS URI!
        result = await pumpfun.create_token(
            token_params,
            "ipfs://QmSu915PwF6zADt2AmwjxWyQmRTg1MLwdt3GEhwm39hoNu"
        )
        
        print("\n🎉 TOKEN DEPLOYED")
        print("=" * 50)
        print(f"🪙 Mint: {result['mint']}")
        print(f"📛 Name: {result['name']}")
        print(f"🏷️  Symbol: {result['symbol']}")
        
        mint = result["mint"]
        
        # ------------------------------------------------
        # Build token context for Claude
        # ------------------------------------------------
        token_context = {
            "name": result["name"],
            "symbol": result["symbol"],
            "description": "this is a test",
            "mint": mint,
            "narrative": "Autonomous AI agent managing its own Pump.fun token"
        }
        
        agent = ClaudeTokenAgent(token_context)
        
        print("\n🤖 Autonomous agent starting...")
        print("🧠 Trading every 5 minutes")
        print("📣 Self-promo every 30 minutes")
        print("=" * 50)
        
        # ------------------------------------------------
        # Start background loops (RUNS FOREVER)
        # ------------------------------------------------
        await asyncio.gather(
            trading_loop(agent, pumpfun, mint),
            promotion_loop(agent)
        )
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())