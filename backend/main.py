import yfinance as yf
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta

app = FastAPI(title="B3 Cotações API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:8000", "http://localhost:8001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuoteRequest(BaseModel):
    ticker: str

class BatchQuoteRequest(BaseModel):
    tickers: List[str]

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
    ma9: Optional[float] = None
    status: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "B3 Cotações API está online"}

@app.get("/test-yahoo")
async def test_yahoo_finance():
    try:
        # Teste básico da Yahoo Finance
        ticker = yf.Ticker("PETR4.SA")
        hist = ticker.history(period="5d")
        
        return {
            "status": "success",
            "ticker": "PETR4.SA",
            "data_available": not hist.empty,
            "latest_price": float(hist['Close'].iloc[-1]) if not hist.empty else None,
            "days_data": len(hist),
            "columns": list(hist.columns) if not hist.empty else []
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/quote", response_model=QuoteResponse)
async def get_quote(request: QuoteRequest):
    try:
        # Yahoo Finance API - Adiciona .SA para ações brasileiras
        ticker_symbol = f"{request.ticker}.SA"
        
        ticker = yf.Ticker(ticker_symbol)
        
        # Busca dados históricos dos últimos 30 dias
        hist = ticker.history(period="1mo")
        
        if hist.empty or hist['Close'].iloc[-1] <= 0:
            raise HTTPException(status_code=404, detail="Ticker não encontrado ou sem dados")
        
        # Busca informações do ticker
        info = ticker.info
        
        # Dados atuais
        current_price = hist['Close'].iloc[-1]
        previous_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        change = current_price - previous_close
        change_percent = (change / previous_close * 100) if previous_close > 0 else 0
        
        # Calcula média móvel de 9 dias
        ma9 = hist['Close'].tail(9).mean() if len(hist) >= 9 else current_price
        status = 'above' if current_price > ma9 else 'below'
        
        # Dados do dia atual
        today_data = hist.iloc[-1]
        
        return QuoteResponse(
            symbol=request.ticker,
            shortName=info.get('shortName', request.ticker),
            longName=info.get('longName', ''),
            regularMarketPrice=current_price,
            regularMarketChange=change,
            regularMarketChangePercent=change_percent,
            regularMarketDayHigh=today_data.get('High', current_price),
            regularMarketDayLow=today_data.get('Low', current_price),
            regularMarketOpen=today_data.get('Open', current_price),
            regularMarketPreviousClose=previous_close,
            regularMarketVolume=int(today_data.get('Volume', 0)),
            fiftyTwoWeekHigh=hist['High'].max() if len(hist) > 0 else current_price * 1.2,
            fiftyTwoWeekLow=hist['Low'].min() if len(hist) > 0 else current_price * 0.8,
            currency="BRL",
            ma9=ma9,
            status=status
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Erro detalhado: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao buscar cotação: {str(e)}")

@app.post("/batch-quotes", response_model=List[QuoteResponse])
async def get_batch_quotes(request: BatchQuoteRequest):
    try:
        # Lista completa de tickers brasileiros
        all_tickers = [
            'PETR4', 'VALE3', 'MGLU3', 'ITUB4', 'BBDC4', 'WEGE3', 'ABEV3', 'BRFS3',
            'GOLL4', 'CIEL3', 'LREN3', 'B3SA3', 'RAIL3', 'ENBR3', 'EMBR3', 'AZUL4',
            'MRFG3', 'TOTS3', 'CVCB3', 'ECOR3', 'MRVE3', 'CYRE3', 'EQTL3', 'PRIO3',
            'GOAU4', 'GGBR4', 'CSNA3', 'USIM5', 'CPLE6', 'CMIG4', 'ELET3', 'AESB3',
            'TAEE11', 'CGAS5', 'SAPR11', 'BRDT3', 'RENT3', 'LWSA3', 'AMER3', 'LUPA3',
            'FRAS3', 'JHSF3', 'EVEN3', 'EZTC3', 'QUAL3', 'RADL3', 'YDUQ3', 'BPAC11',
            'SANB11', 'SIMH3', 'BBAS3', 'NTCO3', 'HAPV3', 'CMIN3', 'SUZB3', 'CCRO3',
            'KROT3', 'RRRP3', 'BRKM5', 'SULA11'
        ]
        
        if request.tickers and len(request.tickers) > 0:
            tickers_to_fetch = [t for t in request.tickers if t in all_tickers]
        else:
            tickers_to_fetch = all_tickers
        
        results = []
        
        # Busca dados em batch usando Yahoo Finance
        # Converte tickers para formato Yahoo Finance (adiciona .SA)
        yahoo_tickers = [f"{ticker}.SA" for ticker in tickers_to_fetch]
        
        print(f"Buscando {len(yahoo_tickers)} tickers: {yahoo_tickers}")
        
        # Download em batch para melhor performance
        try:
            batch_data = yf.download(yahoo_tickers, period="1mo", group_by='ticker')
            print(f"Batch data shape: {batch_data.shape}")
            print(f"Batch data columns: {batch_data.columns.levels[0] if hasattr(batch_data, 'columns') and hasattr(batch_data.columns, 'levels') else 'N/A'}")
            
            for ticker in tickers_to_fetch:
                try:
                    yahoo_ticker = f"{ticker}.SA"
                    
                    try:
                        ticker_data = batch_data[yahoo_ticker]
                    except:
                        print(f"Ticker {yahoo_ticker} não encontrado no batch")
                        # Fallback para busca individual
                        try:
                            ticker_yf = yf.Ticker(yahoo_ticker)
                            hist = ticker_yf.history(period="1mo")
                            
                            if not hist.empty and hist['Close'].iloc[-1] > 0:
                                info = ticker_yf.info
                                current_price = hist['Close'].iloc[-1]
                                previous_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
                                change = current_price - previous_close
                                change_percent = (change / previous_close * 100) if previous_close > 0 else 0
                                ma9 = hist['Close'].tail(9).mean() if len(hist) >= 9 else current_price
                                status = 'above' if current_price > ma9 else 'below'
                                today_data = hist.iloc[-1]
                                
                                results.append(QuoteResponse(
                                    symbol=ticker,
                                    shortName=info.get('shortName', ticker),
                                    longName=info.get('longName', ''),
                                    regularMarketPrice=current_price,
                                    regularMarketChange=change,
                                    regularMarketChangePercent=change_percent,
                                    regularMarketDayHigh=today_data.get('High', current_price),
                                    regularMarketDayLow=today_data.get('Low', current_price),
                                    regularMarketOpen=today_data.get('Open', current_price),
                                    regularMarketPreviousClose=previous_close,
                                    regularMarketVolume=int(today_data.get('Volume', 0)),
                                    fiftyTwoWeekHigh=hist['High'].max() if len(hist) > 0 else current_price * 1.2,
                                    fiftyTwoWeekLow=hist['Low'].min() if len(hist) > 0 else current_price * 0.8,
                                    currency="BRL",
                                    ma9=ma9,
                                    status=status
                                ))
                                print(f"Ticker {ticker} obtido via fallback individual")
                            else:
                                print(f"Dados inválidos para {ticker} via fallback")
                                continue
                        except Exception as e:
                            print(f"Fallback falhou para {ticker}: {str(e)}")
                            continue
                        continue
                        
                        # Verifica se há dados válidos
                        if not ticker_data.empty and ticker_data['Close'].iloc[-1] > 0:
                            # Busca informações adicionais
                            info = yf.Ticker(yahoo_ticker).info
                            
                            # Dados atuais
                            current_price = ticker_data['Close'].iloc[-1]
                            previous_close = ticker_data['Close'].iloc[-2] if len(ticker_data) > 1 else current_price
                            change = current_price - previous_close
                            change_percent = (change / previous_close * 100) if previous_close > 0 else 0
                            
                            # Calcula média móvel de 9 dias
                            ma9 = ticker_data['Close'].tail(9).mean() if len(ticker_data) >= 9 else current_price
                            status = 'above' if current_price > ma9 else 'below'
                            
                            # Dados do dia atual
                            today_data = ticker_data.iloc[-1]
                            
                            results.append(QuoteResponse(
                                symbol=ticker,
                                shortName=info.get('shortName', ticker),
                                longName=info.get('longName', ''),
                                regularMarketPrice=current_price,
                                regularMarketChange=change,
                                regularMarketChangePercent=change_percent,
                                regularMarketDayHigh=today_data.get('High', current_price),
                                regularMarketDayLow=today_data.get('Low', current_price),
                                regularMarketOpen=today_data.get('Open', current_price),
                                regularMarketPreviousClose=previous_close,
                                regularMarketVolume=int(today_data.get('Volume', 0)),
                                fiftyTwoWeekHigh=ticker_data['High'].max() if len(ticker_data) > 0 else current_price * 1.2,
                                fiftyTwoWeekLow=ticker_data['Low'].min() if len(ticker_data) > 0 else current_price * 0.8,
                                currency="BRL",
                                ma9=ma9,
                                status=status
                            ))
                        else:
                            print(f"Dados inválidos para {ticker}")
                            continue
                    else:
                        print(f"Ticker {yahoo_ticker} não encontrado no batch")
                        continue
                        
                except Exception as e:
                    print(f"Erro ao processar {ticker}: {str(e)}")
                    continue
                    
        except Exception as e:
            print(f"Erro no batch download: {str(e)}")
            # Fallback para busca individual se batch falhar
            for ticker in tickers_to_fetch:
                try:
                    yahoo_ticker = f"{ticker}.SA"
                    ticker_yf = yf.Ticker(yahoo_ticker)
                    hist = ticker_yf.history(period="1mo")
                    
                    if not hist.empty and hist['Close'].iloc[-1] > 0:
                        info = ticker_yf.info
                        current_price = hist['Close'].iloc[-1]
                        previous_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
                        change = current_price - previous_close
                        change_percent = (change / previous_close * 100) if previous_close > 0 else 0
                        ma9 = hist['Close'].tail(9).mean() if len(hist) >= 9 else current_price
                        status = 'above' if current_price > ma9 else 'below'
                        today_data = hist.iloc[-1]
                        
                        results.append(QuoteResponse(
                            symbol=ticker,
                            shortName=info.get('shortName', ticker),
                            longName=info.get('longName', ''),
                            regularMarketPrice=current_price,
                            regularMarketChange=change,
                            regularMarketChangePercent=change_percent,
                            regularMarketDayHigh=today_data.get('High', current_price),
                            regularMarketDayLow=today_data.get('Low', current_price),
                            regularMarketOpen=today_data.get('Open', current_price),
                            regularMarketPreviousClose=previous_close,
                            regularMarketVolume=int(today_data.get('Volume', 0)),
                            fiftyTwoWeekHigh=hist['High'].max() if len(hist) > 0 else current_price * 1.2,
                            fiftyTwoWeekLow=hist['Low'].min() if len(hist) > 0 else current_price * 0.8,
                            currency="BRL",
                            ma9=ma9,
                            status=status
                        ))
                except Exception as e:
                    print(f"Fallback falhou para {ticker}: {str(e)}")
                    continue
        
        # Ordena por ticker
        results.sort(key=lambda x: x.symbol)
        
        print(f"Retornando {len(results)} ações de {len(tickers_to_fetch)} solicitadas")
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Erro detalhado: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao buscar cotações: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
