"""Context Check v2-alpha: will this document fit in an AI model, and what will it cost?"""
import json
import os
import sys

import requests
from dotenv import load_dotenv
from openai import OpenAI

CHARS_PER_TOKEN = 4  # rule of thumb for English text
PRICE_PER_MILLION_TOKENS = 3.00  # illustrative USD rate per 1M input tokens

CONTEXT_TIERS = {
    # Illustrative context-window limits (tokens)
    "gemini-4-hydrogen": 1000000,
    "gemini-3.5-flash-lite": 1000000,
    "gpt-5-nano": 400000,
    "claude-haiku-5-5": 200000,
}
 
PRICES= { 
  # US dollars per million tokens: (input, output). Check your provider's page. 
    "gemini-4-hydrogen": (1.50, 7.50),  # free tier in AI Studio: this is the paid price
      "gemini-3.5-flash-lite": (0.30, 2.50),
      "gpt-5-nano": (0.05, 0.40),
      "claude-haiku-5-5": (0.10, 0.50),
  }
  
def estimate_tokens(text):
    """Roughly estimate documents tokens"""
    return max(1, round(len(text) / CHARS_PER_TOKEN))

def estimate_cost(tokens):
    """Estimated input cost in US dollars """
    return tokens / 1_000_000 * PRICE_PER_MILLION_TOKENS

def check_tiers(tokens):
    """Check whether document fits each model's context window."""
    results = {}
    for name, limit in CONTEXT_TIERS.items():
      results[name] = tokens <= limit
    return results


def load_text(source):
    """Load text from a web address or local file."""

    source = source.strip()

    if source.startswith(("http://", "https://")):
        response = requests.get(source, timeout=10)
        response.raise_for_status()
        return response.text

    with open(source, "r", encoding="utf-8") as file:
        return file.read()
   

def build_report(source, text):
    """Collect everything we know about the document in one dictionary."""
    tokens = estimate_tokens(text)
    return {
    "source": source,
    "characters": len(text),
    "words": len(text.split()),
    "estimated_tokens": tokens,
    "estimated_cost_usd": round(estimate_cost(tokens), 4),
    "fits": check_tiers(tokens),
}


def save_report(report, path="report.json"):
    """Write the report to a JSON file that other programs can read."""
    with open(path, "w", encoding="utf-8") as file:
     json.dump(report, file, indent=2)

def summarise (client,model,text):
  """ Ask the AI model for short summary. return (summary, usage)."""
  prompt = ("Summarise this short document in five short bullet points. \n\n"
          f"<document>\n{text}\n<document>")
  
  response =client.chat.completions.create (
    model=model,
    messages=[
      {"role": "user", "content": prompt}]
  )
  return response.choices[0].message.content, response.usage

def cost_of(model, usage):
  """Dollar cost of one call from the real token counts (0 if the model isn't in
    PRICES)."""
  price_in, price_out = PRICES.get(model, (0.0, 0.0))
  return (usage.prompt_tokens * price_in + usage.completion_tokens * price_out)/1_000_000



def main():

    
    if len(sys.argv) > 1:
      source = sys.argv [1]
    else:
      source = input (" File or web address to check:"). strip()

    
    try:
      text = load_text(source)
    except FileNotFoundError:
     print(f"Could not find {source}. Check the name and the folder you are in.")
     return
    except UnicodeDecodeError:
     print(f"{source} doesn't look like a plain text file.")
     return
    except requests.exceptions.RequestException as error:
     print(f"Could not download {source}")
     print(f"Reason: {error}")
     return

    if not text.strip():
      print(f"{source} is empty. There is nothing to check.")
      return
    
    report = build_report(source, text)


    print(f"Characters: {report['characters']:,}")
    print(f"Words: {report['words']:,}")
    print(f"Estimated tokens: {report['estimated_tokens']:,}")
    print(f"Estimated cost: ${report['estimated_cost_usd']:.4f}")

    print("\nContext window check:")
    for tier, fits in report["fits"].items():
     if fits:
      status = "FITS" if fits else "TOO BIG"
      print(f"  {tier}: {status}")
      
    save_report(report)
    print("Saved report.json")

  #load API cxonfigration
    load_dotenv()
    


    model = os.getenv("LLM_MODEL")
    
    
    
    try:
        client = OpenAI(
            api_key=os.environ["LLM_API_KEY"],
            base_url=os.getenv("LLM_BASE_URL")
        )

        summary, usage = summarise(client, model, text)

        print(f"\nSummary from {model}:")
        print(summary)

        print(
            f"Real tokens: {usage.prompt_tokens:,} in "
            f"· {usage.completion_tokens:,} out"
        )

        print(
            f"Real cost: ${cost_of(model, usage):.4f} "
            f"(estimate was {report['estimated_tokens']:,} tokens)"
        )

    
  
    except Exception as error:
      print("\nAI API error:")
      print("Error type:", type(error).__name__)
      print("Error details:", repr(error))

      if hasattr(error, "response") and error.response is not None:
        print("Server response:")
        print(error.response.text)



if __name__ == "__main__":
    main()

