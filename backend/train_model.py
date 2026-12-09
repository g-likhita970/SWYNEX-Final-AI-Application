"""Train an EMSCAD TF-IDF + Logistic Regression model and print held-out metrics."""
import os, joblib
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,roc_auc_score
root=Path(__file__).resolve().parent
csv=Path(os.getenv("EMSCAD_CSV",root/"data"/"emscad.csv"))
if not csv.exists(): raise SystemExit(f"Dataset not found: {csv}. Download EMSCAD and put it at backend/data/emscad.csv.")
df=pd.read_csv(csv).fillna("")
if "fraudulent" not in df: raise SystemExit("Expected target column 'fraudulent'.")
cols=[c for c in ["title","company_profile","description","requirements","benefits","location","department","employment_type","required_experience","required_education","industry","function"] if c in df]
if not cols: raise SystemExit("No expected job text columns found.")
X=df[cols].astype(str).agg(" ".join,axis=1);y=df["fraudulent"].astype(int)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
model=Pipeline([("tfidf",TfidfVectorizer(stop_words="english",ngram_range=(1,2),max_features=100000,min_df=2)),("lr",LogisticRegression(max_iter=1500,class_weight="balanced"))])
model.fit(Xtr,ytr);pred=model.predict(Xte);proba=model.predict_proba(Xte)[:,1]
print("Held-out test metrics")
print("Accuracy:",round(accuracy_score(yte,pred),4))
print("Precision:",round(precision_score(yte,pred,zero_division=0),4))
print("Recall:",round(recall_score(yte,pred,zero_division=0),4))
print("F1:",round(f1_score(yte,pred,zero_division=0),4))
print("ROC-AUC:",round(roc_auc_score(yte,proba),4))
out=root/"data"/"model.joblib";out.parent.mkdir(exist_ok=True);joblib.dump(model,out);print("Saved",out)
