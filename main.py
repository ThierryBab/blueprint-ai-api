from http.client import HTTPException

from fastapi import FastAPI
import os
from openai import OpenAI
from fastapi.middleware.cors import CORSMiddleware

from models.DCARequest import DCARequest
from models.ProjectionRequest import ProjectionRequest

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

app = FastAPI()

# Add CORS middleware here
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/generate-dca")
def generate_dca(request: DCARequest):
    monthly_amount = round(request.amount / request.months, 2)
    accounts_str = ", ".join(request.accounts)

    prompt = (
            f"DCA plan: investor age {request.age}, risk {request.risk}, horizon {request.horizon}, "
            f"monthly amount: ${monthly_amount}. Accounts: {accounts_str}. "
            "For each account, suggest 1-2 symbols (CAD ETFs or US stocks) and the amount to invest. "
            + (
                "If risk is high and age is under 30, prioritize riskier growth stocks and ETFs. "
                if request.risk.lower() == "high" and request.age < 30 else ""
            )
            + "Respond ONLY with a JSON array like: "
            + '[{"account": "Non-Reg USD", "symbols": [{"symbol": "GOOGL", "amount": 285}]}]'
    )

    response = client.responses.create(
        model="gpt-5-nano",
        input=prompt
    )

    return {"content": response.output_text}


@app.post("/project-returns")
def project_returns(request: ProjectionRequest):
    prompt = (
        f"Analyze this DCA investment plan: {request.plan}. "
        f"Assume the investor invests ${request.monthly_amount} monthly for {request.years} years. "
        "For each symbol, estimate a realistic average annual return (based on long-term data up to 2024), "
        "and compute the projected value of each holding and the overall portfolio after the investment period. "
        "Return ONLY valid JSON (no text outside). Use this structure:\n\n"
        "{"
        "\"symbols\": ["
        "{\"symbol\": \"AAPL\", \"annual_return\": 0.12, \"projected_value\": 12345},"
        "{\"symbol\": \"ZSP\", \"annual_return\": 0.08, \"projected_value\": 6789}"
        "],"
        "\"total_invested\": 12000,"
        "\"total_projected_value\": 14500,"
        "\"gain_percent\": 20.8,"
        "\"summary\": \"Your portfolio could grow about 20% over 5 years with tech leading performance.\""
        "}"
    )

    response = client.responses.create(
        model="gpt-5-nano",
        input=prompt
    )

    return {"content": response.output_text}