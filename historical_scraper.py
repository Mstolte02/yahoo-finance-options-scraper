import yfinance as yf

def fetch_historical_data():
    # Prompt the user to input the stock ticker
    ticker = input("Enter the stock ticker symbol (e.g., DKNG): ").upper()
    
    # Create a Ticker object using the provided ticker symbol
    stock = yf.Ticker(ticker)
    
    # Fetch historical monthly data
    df = stock.history(period="max", interval="1mo")
    
    # Check if data is available
    if df.empty:
        print(f"No data available for ticker: {ticker}")
    else:
        # Save the data to a CSV file
        file_name = f'{ticker}_historical_data.csv'
        df.to_csv(file_name, index=True)
        print(f"Data for {ticker} saved to {file_name}")
        print(df)

# Call the function to fetch and save data
fetch_historical_data()
