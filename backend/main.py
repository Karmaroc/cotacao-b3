from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yfinance as yf
from typing import Optional

app = FastAPI(title="B3 Cotações API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuoteRequest(BaseModel):
    ticker: str

class QuoteResponse(BaseModel):
    symbol: str
    shortName: Optional[str] = None
    longName: Optional[str] = None
    regularMarketPrice: Optional[float] = None
    regularMarketChange: Optional[float] = None
    regularMarketChangePercent: Optional[float] = None
    regularMarketDayHigh: Optional[float] = None
    regularMarketDayLow: Optional[float] = None
    regularMarketOpen: Optional[float] = None
    regularMarketPreviousClose: Optional[float] = None
    regularMarketVolume: Optional[int] = None
    fiftyTwoWeekHigh: Optional[float] = None
    fiftyTwoWeekLow: Optional[float] = None
    currency: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "B3 Cotações API está online"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/quote", response_model=QuoteResponse)
async def get_quote(request: QuoteRequest):
    try:
        ticker_symbol = f"{request.ticker}.SA"
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="1d")
        
        if hist.empty:
            raise HTTPException(status_code=404, detail="Ticker não encontrado")
        
        info = ticker.info
        current_price = hist['Close'].iloc[-1]
        open_price = hist['Open'].iloc[-1]
        high_price = hist['High'].iloc[-1]
        low_price = hist['Low'].iloc[-1]
        volume = hist['Volume'].iloc[-1]
        
        previous_close = hist['Close'].iloc[-2] if len(hist) > 1 else open_price
        change = current_price - previous_close
        change_percent = (change / previous_close) * 100 if previous_close != 0 else 0
        
        week52_hist = ticker.history(period="52wk")
        week52_high = week52_hist['High'].max()
        week52_low = week52_hist['Low'].min()
        
        return QuoteResponse(
            symbol=request.ticker,
            shortName=info.get("shortName", request.ticker),
            longName=info.get("longName", ""),
            regularMarketPrice=float(current_price),
            regularMarketChange=float(change),
            regularMarketChangePercent=float(change_percent),
            regularMarketDayHigh=float(high_price),
            regularMarketDayLow=float(low_price),
            regularMarketOpen=float(open_price),
            regularMarketPreviousClose=float(previous_close),
            regularMarketVolume=int(volume),
            fiftyTwoWeekHigh=float(week52_high),
            fiftyTwoWeekLow=float(week52_low),
            currency="BRL"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao buscar cotação: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
