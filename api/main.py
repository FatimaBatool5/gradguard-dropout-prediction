"""FastAPI service. Run from the project folder: uvicorn api.main:app --port 8000"""
import json
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

MODELS = Path("models").resolve()
model = joblib.load(MODELS / "model.pkl")
meta = json.loads((MODELS / "metadata.json").read_text())


class Student(BaseModel):
    model_config = ConfigDict(extra="forbid")
    course: int
    daytime_attendance: int = Field(ge=0, le=1)
    previous_grade: float = Field(ge=0, le=200)
    admission_grade: float = Field(ge=0, le=200)
    age: int = Field(ge=15, le=100)
    scholarship_holder: int = Field(ge=0, le=1)
    fees_up_to_date: int = Field(ge=0, le=1)
    debtor: int = Field(ge=0, le=1)
    units_enrolled: int = Field(ge=0, le=30)
    units_evaluations: int = Field(ge=0, le=60)
    units_approved: int = Field(ge=0, le=30)
    sem1_grade: float = Field(ge=0, le=20)

    @model_validator(mode="after")
    def check(self):
        if self.units_approved > self.units_enrolled:
            raise ValueError("units_approved cannot exceed units_enrolled")
        if self.course not in meta["courses"]:
            raise ValueError(f"unknown course code; allowed: {meta['courses']}")
        return self


app = FastAPI(title="Student Dropout Early-Warning API")


@app.get("/health")
def health():
    return {"status": "ok", "model": meta["model"]}


@app.post("/predict")
def predict(student: Student):
    try:
        p = float(model.predict_proba(pd.DataFrame([student.model_dump()]))[0, 1])
    except Exception:
        raise HTTPException(500, "Prediction failed")
    return {
        "prediction": "Dropout" if p >= 0.5 else "Graduate",
        "dropout_probability": round(p, 3),
        "risk_level": "High" if p >= 0.6 else "Medium" if p >= 0.3 else "Low",
        "note": "Use only to offer support, not to penalize.",
    }
