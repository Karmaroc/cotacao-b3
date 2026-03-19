import yfinance as yf

# Teste diferentes formatos de tickers
print("Testando diferentes formatos de tickers...")

test_tickers = [
    "PETR4.SA",  # Padrão brasileiro
    "PETR4",     # Sem sufixo
    "VALE3.SA",  # Outra ação brasileira
    "AAPL",      # Ação americana para teste
]

for ticker_symbol in test_tickers:
    try:
        print(f"\nTestando {ticker_symbol}...")
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="5d")
        
        print(f"Shape: {hist.shape}")
        print(f"Vazio: {hist.empty}")
        
        if not hist.empty:
            print(f"Último preço: {hist['Close'].iloc[-1]}")
            print(f"✅ {ticker_symbol} funcionou!")
        else:
            print(f"❌ {ticker_symbol} sem dados")
            
    except Exception as e:
        print(f"❌ Erro em {ticker_symbol}: {e}")

print("\nTeste concluído.")
