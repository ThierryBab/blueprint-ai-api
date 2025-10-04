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
        f"Generate a single-month DCA investment plan for an investor who is {request.age} years old, "
        f"with {request.risk} risk tolerance and a {request.horizon} investment horizon. "
        f"The total monthly amount to invest is ${monthly_amount}. "
        f"Include allocations only for these accounts: {accounts_str}. "
        "For each account, suggest 1 to 3 symbols (CAD ETFs or US stocks) with the dollar amount to invest in each. "
        "Return ONLY a JSON array in this format: "
        "[{\"account\": \"Non-Reg USD\", \"symbols\": [{\"symbol\": \"GOOGL\", \"amount\": 285}, {\"symbol\": \"META\", \"amount\": 740}]}]. "
        "Do not include any text outside the JSON array. Use only numbers for amounts."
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