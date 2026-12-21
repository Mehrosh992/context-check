# Context Check
Mehrosh992
A command-line tool that tells you whether a document will fit into an AI model,
and roughly what it would cost to process. It works on a local text file or a web address.
## The problem
Businesses want to use AI models on their own documents: contracts, policies, reports.
Before they start, they ask two questions:
1. **Will this document fit?** Every AI model can only read a limited number of tokens at
once.
2. **What will it cost?** AI providers charge per token.
Context Check answers both in a second, without calling an AI model.


## Example
```text
  File or web address to check: sample.txt
Characters: 2,476
Words: 416
Estimated tokens: 619
Estimated cost: $0.0019
  Small (8K): fits
  Standard (128K): fits
  Large (200K): fits
  Extra-large (1M): fits
Saved report.json
,,,,
## Setup
You need Python 3.12 or newer and Git.
```bash
git clone https://github.com/Mehrosh992/context-check.git
cd context-check
python3 -m venv venv              
source venv/bin/activate          
pip install -r requirements.txt
```
## Usage
```bash
python main.py sample.txt                   
# Windows: python -m venv venv
# Windows (Git Bash): source venv/Scripts/activate
# a local text file
python main.py https://example.com/doc.txt  # a web address
python main.py                              
# asks you for a file or address
```
The results are printed and also saved to `report.json`, so other programs can use them.
## How it works- Loads the text from a file, or downloads it with `requests` (10-second timeout).- Estimates tokens with a rule of thumb: about 4 characters per token for English.- Estimates cost at an illustrative $3.00 per million tokens.- Checks the token count against four context sizes stored in a dictionary.- Gives a friendly message for missing files, non-text files and failed downloads.
## Limitations- The token count is an **estimate**. Real models split text differently, and other
languages (such as Urdu) and code usually use more tokens.- The price and the four context sizes are **illustrative**, not real model figures.- Plain text only: PDF and Word files aren't supported yet.
## Next steps- Count tokens exactly with a real tokenizer.- Support PDF and Word documents.- Send the document to an AI model and get a summary (Week 2).
