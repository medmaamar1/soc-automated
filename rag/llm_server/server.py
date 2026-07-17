from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
import torch


class GenReq(BaseModel):
    inputs: str
    parameters: dict = {}


app = FastAPI()

MODEL_NAME = "google/flan-t5-small"

print('Loading model', MODEL_NAME)
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
pipe = pipeline("text2text-generation", model=model, tokenizer=tokenizer, framework="pt")
print('Model loaded')


@app.post('/generate')
def generate(req: GenReq):
    try:
        params = req.parameters or {}
        max_new_tokens = params.get('max_new_tokens', 128)
        temperature = params.get('temperature', 0)
        do_sample = temperature > 0
        out = pipe(req.inputs, max_new_tokens=max_new_tokens, do_sample=do_sample, temperature=temperature)
        if isinstance(out, list) and len(out) > 0 and 'generated_text' in out[0]:
            return {'generated_text': out[0]['generated_text']}
        return {'generated_text': str(out)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
