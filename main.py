import re
import pickle
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel  # type: ignore[reportMissingImports]
from tensorflow.keras.models import load_model  # type: ignore[reportMissingModuleSource]
from tensorflow.keras.preprocessing.sequence import pad_sequences  # type: ignore[reportMissingImports]
from fastapi.middleware.cors import CORSMiddleware  # type: ignore[reportMissingImports]


Model_Path='Bigru_model.keras'
Tokenizer_Path='tokenizer.pkl'

Classes=['sadness', 'joy', 'love', 'anger', 'fear', 'surprise']


# Load once when server starts

model=load_model(Model_Path)
with open(Tokenizer_Path,'rb') as f:
    tokenizer=pickle.load(f)


Max_Len=200
Padding='post'


app=FastAPI(title="SENTIMENT ANALYSIS______________")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

#INput (our input will be text to predict sentiment of that statement:)


class TextInput(BaseModel):
    text:str


## as we working with text we need to clean it or preprocess it to make it like our train data so it can easily predict :

def clean_text(text):
    text=text.lower()
    text=re.sub(r"[^a-z\s]", "", text)
    return text.strip()



@app.get('/')
def home():
    return "Welcome to Sentiment Alnalysis"


@app.post('/predict')
def predict(data:TextInput):
    text=clean_text(data.text)
    if not text:
        raise HTTPException(status_code=400,detail="Write in proper english text:")
    seq=tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=Max_Len, padding=Padding)
    probs=model.predict(padded,verbose=0)[0]


    best=int(probs.argmax())


    return {
        "emotion": Classes[best],
        "confidence": round(float(probs[best]), 4),
        "all_scores": {c: round(float(p), 4) for c, p in zip(Classes, probs)},
    }