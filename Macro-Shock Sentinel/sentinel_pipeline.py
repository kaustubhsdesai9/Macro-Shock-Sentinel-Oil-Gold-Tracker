import yfinance as yf
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime, timedelta
import logging
import os

# Set up logging
log_file = os.path.join(os.path.dirname(__file__), 'sentinel.log')
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Tickers
TICKERS = {
    'WTI_Price': 'CL=F',
    'Brent_Price': 'BZ=F',
    'Gold_Price': 'GC=F',
    'VIX': '^VIX',
    'Copper_Price': 'HG=F',
    'Shipping_Proxy': 'ZIM'
}

def get_sheet_client():
    scope = [
        'https://spreadsheets.google.com/feeds',
        'https://www.googleapis.com/auth/drive'
    ]
    creds_path = os.path.join(os.path.dirname(__file__), 'supply-shock-data-5e1773170b69.json')
    
    if not os.path.exists(creds_path):
        logging.error(f"Credentials file not found at: {creds_path}")
        return None
        
    creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
    client = gspread.authorize(creds)
    # Open the Google Sheet using its specific Document ID
    return client.open_by_key("14qwhnDsUB2LNKND_E8H5Ri5UKSbgxJi5gBKoMRLSKtU").sheet1

def get_last_date(sheet):
    try:
        first_row = sheet.row_values(1)
        columns = ['Date', 'WTI_Price', 'Brent_Price', 'Gold_Price', 'VIX', 'Copper_Price', 'Shipping_Proxy', 'Supply_Stress_Index', 'Timestamp']
        if not first_row:
            sheet.append_row(columns)
            
        all_dates = sheet.col_values(1)
        valid_dates = [d for d in all_dates[1:] if d.count('-') == 2] # Simple format check
        
        if valid_dates:
            return max(valid_dates)
    except Exception as e:
        logging.error(f"Error reading dates from sheet: {e}")
    
    # Default fallback to 7 days ago if no data exists
    return (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

def fetch_data(start_date):
    # End date is tomorrow to ensure today's data is fully captured
    end_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    daily_data = {}
    
    for name, ticker in TICKERS.items():
        try:
            tick_data = yf.Ticker(ticker)
            hist = tick_data.history(start=start_date, end=end_date)
            for date_obj, row in hist.iterrows():
                d_str = date_obj.strftime('%Y-%m-%d')
                if d_str not in daily_data:
                    daily_data[d_str] = {'Date': d_str, 'Timestamp': timestamp}
                
                last_price = row['Close']
                if not pd.isna(last_price):
                    daily_data[d_str][name] = round(float(last_price), 2)
                else:
                    daily_data[d_str][name] = None
                    
            logging.info(f"Successfully fetched historical {name} from {start_date}")
        except Exception as e:
            logging.error(f"Error fetching data for {name} ({ticker}): {e}", exc_info=True)
            
    return daily_data

def calculate_stress_index(data_dict):
    try:
        wti = data_dict.get('WTI_Price')
        vix = data_dict.get('VIX')
        
        if wti is not None and vix is not None and not pd.isna(wti) and not pd.isna(vix):
            # Simple normalization bounds
            wti_norm = max(0, min((wti - 40) / (130 - 40), 1))
            vix_norm = max(0, min((vix - 10) / (80 - 10), 1))
            
            # Weighted average (60% VIX, 40% WTI)
            stress_index = (vix_norm * 0.6) + (wti_norm * 0.4)
            data_dict['Supply_Stress_Index'] = round(stress_index, 4)
        else:
            data_dict['Supply_Stress_Index'] = None
    except Exception as e:
        data_dict['Supply_Stress_Index'] = None
        logging.error(f"Error calculating Supply Stress Index: {e}", exc_info=True)
    return data_dict

def push_to_gsheets(sheet, processed_data):
    try:
        all_dates = sheet.col_values(1)
        columns = ['Date', 'WTI_Price', 'Brent_Price', 'Gold_Price', 'VIX', 'Copper_Price', 'Shipping_Proxy', 'Supply_Stress_Index', 'Timestamp']
        
        # Sort dates to process chronologically
        for d_str in sorted(processed_data.keys()):
            data = processed_data[d_str]
            row_data = [data.get(col, '') for col in columns]
            
            if d_str in all_dates:
                row_index = all_dates.index(d_str) + 1
                cell_range = f'A{row_index}:I{row_index}'
                sheet.update(values=[row_data], range_name=cell_range)
                logging.info(f"Updated existing backfill data for date: {d_str} at row {row_index}")
            else:
                sheet.append_row(row_data)
                all_dates.append(d_str) # Keep local tracking up to date
                logging.info(f"Appended new backfill data for date: {d_str}")

    except Exception as e:
        logging.error(f"Error updating Google Sheets: {e}", exc_info=True)

def main():
    logging.info("--- Starting Macro-Shock Sentinel Pipeline (Backfill Enabled) ---")
    
    sheet = get_sheet_client()
    if not sheet:
        return
        
    last_date = get_last_date(sheet)
    logging.info(f"Last recorded date in sheet: {last_date}")
    
    # Fetch data from the last date (inclusive) to today
    raw_data = fetch_data(last_date)
    
    # Calculate stress index for all fetched days
    for d_str, row_dict in raw_data.items():
        raw_data[d_str] = calculate_stress_index(row_dict)
        
    push_to_gsheets(sheet, raw_data)
    logging.info("--- Pipeline Execution Finished ---\n")

if __name__ == "__main__":
    main()
