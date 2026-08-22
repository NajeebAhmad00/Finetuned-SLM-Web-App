import sys
from pathlib import Path

import torch
import tiktoken

from app.model import gpt
from app.model.generation import (
    generate,
    text_to_token_ids,
    token_ids_to_text
)

# --------------------------------------------------
# Configuration
# --------------------------------------------------

MODEL_PATH = Path('models/model.pth')

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

MAX_NEW_TOKENS = 256
CONTEXT_SIZE = 1024
TEMPERATURE = 0.3
TOP_K = 20
EOS_ID = 50256

# --------------------------------------------------
# Make serialized model classes available
# --------------------------------------------------

for name in dir(gpt):
    obj = getattr(gpt, name)

    if isinstance(obj, type):
        setattr(sys.modules['__main__'], name, obj)

# --------------------------------------------------
# Load model
# --------------------------------------------------

print(f"Loading SLM on {DEVICE}...")

model = torch.load(
    MODEL_PATH,
    map_location=DEVICE,
    weights_only=False
)

model.to(DEVICE)
model.eval()

# --------------------------------------------------
# Tokenizer
# --------------------------------------------------

tokenizer = tiktoken.get_encoding("gpt2")

print("SLM loaded successfully.")

def generate_response(input_text: str) -> str:
    prompt = (
        "Below is an instruction that describes a task. "
        "Write a response that appropriately completes the request.\n\n"
        "### Instruction:\n"
        f"{input_text}\n\n"
        "### Response:\n"
    )

    token_ids = text_to_token_ids(
        prompt,
        tokenizer,
        DEVICE
    )

    with torch.no_grad():

        generated_token_ids = generate(
            model=model,
            idx=token_ids,
            max_new_tokens=MAX_NEW_TOKENS,
            context_size=CONTEXT_SIZE,
            temperature=TEMPERATURE,
            top_k=TOP_K,
            eos_id=EOS_ID
        )

    generated_text = token_ids_to_text(
        generated_token_ids,
        tokenizer
    )

    response_text = generated_text[len(prompt):]

    return response_text.strip()