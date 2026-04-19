"""
ai_helper.py - Groq AI integration for WanderWise
Uses llama-3.3-70b-versatile (FREE at console.groq.com)
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

def call_groq(system_prompt: str, user_message: str, max_tokens: int = 1500) -> str:
    # Try multiple ways to get the key
    api_key = os.environ.get('GROQ_API_KEY', '').strip()

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not set!\n"
            "Fix: Create a .env file in your project folder with:\n"
            "GROQ_API_KEY=your-key-here\n"
            "Get a free key at: https://console.groq.com"
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_message}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }

    try:
        response = requests.post(GROQ_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 401:
            raise RuntimeError("Invalid API key. Check your GROQ_API_KEY in .env file.")
        if response.status_code == 429:
            raise RuntimeError("Rate limit hit. Wait a minute and try again.")
        if response.status_code != 200:
            raise RuntimeError(f"Groq API error {response.status_code}: {response.text[:200]}")
        return response.json()["choices"][0]["message"]["content"]
    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out. Check your internet connection.")
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Cannot connect to Groq API. Check your internet connection.")


def generate_itinerary(destination, country, days, budget, currency, style, travelers, interests):
    system = """You are WanderWise AI, an expert budget travel planner.
You give practical, detailed, money-saving travel advice.
Always format responses in clean markdown with emojis.
Focus on real tips, actual cost estimates, and hidden gems."""

    interests_text = f"Interests: {interests}" if interests else ""
    msg = f"""Create a detailed {days}-day budget travel itinerary for {destination}, {country}.

Budget: {currency} {budget} total for {travelers} traveler(s)
Travel Style: {style}
{interests_text}

Format EXACTLY as:

## 🗺️ {destination} — {days}-Day Budget Itinerary

### 💰 Budget Breakdown
| Category | Estimated Cost ({currency}) |
|---|---|
| Accommodation | |
| Food & Drinks | |
| Transport | |
| Activities | |
| Miscellaneous | |
| **TOTAL** | |

---

### 📅 Day-by-Day Plan

**Day 1: [Theme]**
- 🌅 Morning: [activity + cost tip]
- ☀️ Afternoon: [activity + cost tip]
- 🌙 Evening: [activity + cost tip]
- 🍽️ Eat at: [budget restaurant recommendation with price]
- 🏨 Stay: [budget accommodation tip with price range]
- 💸 Day Budget: ~{currency} [amount]

(repeat for all {days} days)

---

### 🏨 Budget Accommodation Options
[3 options with price range per night]

### 🚌 Getting Around
[transport tips with costs]

### 🍜 Must-Try Budget Foods
[5 local foods with prices]

### 💡 Top Money-Saving Tips
[5 specific tips for this destination]

### ⚠️ Tourist Traps to Avoid
[2-3 common mistakes]"""

    return call_groq(system, msg, max_tokens=2000)


def generate_packing_list(destination, country, days, month):
    system = "You are a smart travel packing advisor. Give practical, minimal packing lists."
    msg = f"""Create a smart packing list for {days} days in {destination}, {country} in {month}.

## 🎒 Packing List: {destination} ({month})

### 👕 Clothing (pack light!)
- [item] — [quantity/reason]

### 🧴 Toiletries & Health
[essentials only, remember liquids rule for flights]

### 📱 Tech & Documents
[list with emphasis on copies/backups]

### 💊 Medicine & Safety
[list]

### 🎯 {destination}-Specific Items
[unique items for this destination/climate]

### ❌ Leave These Behind
[common over-packing mistakes]

💡 **Pro Packing Tip:** [one smart hack]"""

    return call_groq(system, msg, max_tokens=1000)


def generate_budget_tips(destination, country, budget, currency, travelers):
    country_text = f", {country}" if country else ""
    budget_text = f"\nTotal budget: {currency} {budget} for {travelers} person(s)." if budget else ""
    system = "You are a budget travel expert who has traveled to every country on a shoestring budget."
    msg = f"""Give me the ultimate budget travel guide for {destination}{country_text}.{budget_text}

## 💰 Budget Guide: {destination}

### 🏆 Budget Rating
[Easy/Moderate/Challenging + why, best time to visit for budget]

### 📊 Daily Cost Estimates
| Expense | Budget Traveler | Mid-range |
|---|---|---|
| Hostel/Guesthouse | | |
| Street food meal | | |
| Sit-down restaurant | | |
| Local transport | | |
| Attraction entry avg | | |
| **Total per day** | | |

### 🔥 Top 10 Free Things To Do
1. [activity]
2. [activity]
(continue to 10)

### 🛒 Where Locals Eat & Shop
[markets, streets, areas tourists miss]

### 📱 Essential Apps for This Trip
[5 apps with brief reason each]

### 🗣️ Useful Local Phrases
| English | Local | Pronunciation |
|---|---|---|
| Hello | | |
| Thank you | | |
| How much? | | |
| Too expensive | | |
| Where is...? | | |

### 🚨 Common Scams to Avoid
[3 specific scams with how to avoid them]

### ✈️ Getting There Cheap
[budget flight and transport tips]"""

    return call_groq(system, msg, max_tokens=1500)


def chat_with_ai(message, destination, budget, currency):
    dest_context = f"Currently discussing: {destination}" if destination else "General travel advice"
    budget_context = f"User budget: {currency} {budget}" if budget else "Budget not specified"

    system = f"""You are WanderWise AI, a friendly and expert budget travel assistant.
{dest_context}
{budget_context}

You specialize in:
- Finding the cheapest flights and accommodation
- Budget meal recommendations and street food guides
- Free and low-cost attractions
- Local transport tips
- Safety and scam avoidance
- Visa and documentation help
- Currency exchange and payment tips
- Packing advice
- Off-season travel timing

Be conversational, practical, specific and always budget-conscious.
Use markdown formatting with emojis to make responses easy to read.
Give actual numbers and prices where possible."""

    return call_groq(system, message, max_tokens=800)
