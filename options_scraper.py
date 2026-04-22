import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

def format_excel_options_chain(ticker_symbol='DKNG'):
    # Create ticker object
    ticker = yf.Ticker(ticker_symbol)
    current_price = ticker.fast_info['lastPrice']
    risk_free_rate = 0.0453
    
    print(f"Current stock price for {ticker_symbol}: ${current_price:.2f}")
    
    # Get all options data
    calls_list = []
    puts_list = []
    
    # Process each expiration date
    for exp_date in ticker.options[:10]:
        try:
            opt = ticker.option_chain(exp_date)
            
            # Process calls
            calls = opt.calls.copy()
            calls['Expire Date'] = exp_date
            calls['Time from Present'] = (pd.to_datetime(exp_date) - pd.Timestamp.now()).days
            calls['PV(EX)'] = calls['strike'] * np.exp(-risk_free_rate * calls['Time from Present']/365)
            calls['C + PV(EX) - S'] = calls['lastPrice'] + calls['PV(EX)'] - current_price
            calls['Difference from Put'] = calls['C + PV(EX) - S'] - calls['lastPrice']
            calls_list.append(calls)
            
            # Process puts
            puts = opt.puts.copy()
            puts['Expire Date'] = exp_date
            puts['Time from Present'] = (pd.to_datetime(exp_date) - pd.Timestamp.now()).days
            puts_list.append(puts)
            
            print(f"Processed options for expiration date: {exp_date}")
            
        except Exception as e:
            print(f"Error processing expiration date {exp_date}: {str(e)}")
            continue
    
    # Combine data
    all_calls = pd.concat(calls_list)
    all_puts = pd.concat(puts_list)
    
    # Create Excel writer object
    with pd.ExcelWriter('dkng_options.xlsx', engine='xlsxwriter') as writer:
        # Get workbook and add formats
        workbook = writer.book
        
        # Add formats
        header_format = workbook.add_format({
            'bold': True,
            'text_wrap': True,
            'valign': 'top',
            'bg_color': '#D9D9D9',
            'border': 1
        })
        
        number_format = workbook.add_format({
            'num_format': '#,##0.00',
            'border': 1
        })
        
        percent_format = workbook.add_format({
            'num_format': '0.00%',
            'border': 1
        })
        
        integer_format = workbook.add_format({
            'num_format': '#,##0',
            'border': 1
        })
        
        # Create summary worksheet
        summary_sheet = workbook.add_worksheet('Summary')
        summary_sheet.write('A1', 'Stock Symbol')
        summary_sheet.write('B1', ticker_symbol)
        summary_sheet.write('A2', 'Current Price')
        summary_sheet.write('B2', current_price, number_format)
        summary_sheet.write('A3', 'Risk-free Rate')
        summary_sheet.write('B3', risk_free_rate, percent_format)
        summary_sheet.write('A4', 'Date Generated')
        summary_sheet.write('B4', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Write calls data
        calls_sheet = workbook.add_worksheet('Calls')
        
        # Format calls data
        calls_data = all_calls[[
            'contractSymbol', 'lastTradeDate', 'Expire Date', 'lastPrice',
            'bid', 'ask', 'change', 'percentChange', 'volume', 'openInterest',
            'impliedVolatility', 'Time from Present', 'PV(EX)', 'C + PV(EX) - S',
            'Difference from Put'
        ]].copy() 
        
        numeric_cols = ['lastPrice', 'bid', 'ask', 'change', 'percentChange', 'volume', 
                       'openInterest', 'impliedVolatility', 'PV(EX)', 'C + PV(EX) - S',
                       'Difference from Put']
        for col in numeric_cols:
            if col in calls_data.columns:
                calls_data[col] = pd.to_numeric(calls_data[col], errors='coerce')
        
        # Write headers
        for col_num, value in enumerate(calls_data.columns.values):
            calls_sheet.write(0, col_num, value, header_format)
        
        # Write data with formatting
        for row_num, row in enumerate(calls_data.values):
            for col_num, value in enumerate(row):
                if pd.isna(value):
                    calls_sheet.write(row_num + 1, col_num, '')
                    continue
                
                col_name = calls_data.columns[col_num]
                
                if col_name in ['volume', 'openInterest', 'Time from Present']:
                    calls_sheet.write(row_num + 1, col_num, float(value) if pd.notnull(value) else '', integer_format)
                elif col_name in ['percentChange', 'impliedVolatility']:
                    calls_sheet.write(row_num + 1, col_num, float(value)/100 if pd.notnull(value) else '', percent_format)
                elif isinstance(value, (float, int, np.integer, np.floating)):
                    calls_sheet.write(row_num + 1, col_num, float(value), number_format)
                else:
                    calls_sheet.write(row_num + 1, col_num, str(value))
        
        # Write puts data
        puts_sheet = workbook.add_worksheet('Puts')
        
        # Format puts data
        puts_data = all_puts[[
            'contractSymbol', 'lastTradeDate', 'Expire Date', 'lastPrice',
            'bid', 'ask', 'change', 'percentChange', 'volume', 'openInterest',
            'impliedVolatility', 'Time from Present'
        ]].copy()  # Make a copy to avoid SettingWithCopyWarning
        
        # Convert numeric columns to float where necessary
        for col in numeric_cols:
            if col in puts_data.columns:
                puts_data[col] = pd.to_numeric(puts_data[col], errors='coerce')
        
        # Write headers
        for col_num, value in enumerate(puts_data.columns.values):
            puts_sheet.write(0, col_num, value, header_format)
        
        # Write data with formatting
        for row_num, row in enumerate(puts_data.values):
            for col_num, value in enumerate(row):
                if pd.isna(value):
                    puts_sheet.write(row_num + 1, col_num, '')
                    continue
                
                col_name = puts_data.columns[col_num]
                
                if col_name in ['volume', 'openInterest', 'Time from Present']:
                    puts_sheet.write(row_num + 1, col_num, float(value) if pd.notnull(value) else '', integer_format)
                elif col_name in ['percentChange', 'impliedVolatility']:
                    puts_sheet.write(row_num + 1, col_num, float(value)/100 if pd.notnull(value) else '', percent_format)
                elif isinstance(value, (float, int, np.integer, np.floating)):
                    puts_sheet.write(row_num + 1, col_num, float(value), number_format)
                else:
                    puts_sheet.write(row_num + 1, col_num, str(value))
        
        print(f"Excel file has been created: dkng_options.xlsx")

if __name__ == "__main__":
    try:
        format_excel_options_chain()
    except Exception as e:
        print(f"An error occurred: {str(e)}")