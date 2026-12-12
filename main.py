"""Context check v0.2: will this document fit in an AI model , what will it cost?"""
CHARS_PER_TOKEN =  4
PRICE_PER_MILLION_TOKENS = 3.00

def estimate_tokens(text):
    """ Roughly estimate how many tokens an AI model would see in this text."""
    return max(1, round( len(text)  / CHARS_PER_TOKEN ))

def estimate_cost(text):
    """ Estimated input cost in Us dollars at the illustrative rate."""
    return tokens/ 1000_000 * PRICE_PER_MILLION_TOKENS

text= input( "paete some text: ")
tokens = estimate_tokens (text)

print(f"charcters: {len(text)}")
print (f"Words: {len(text.split())}")
print (f"estimated tokens: {tokens}")
print (f"Estimated cost: ${estimate_cost(tokens):.6f}")