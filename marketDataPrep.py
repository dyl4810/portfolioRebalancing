import yfinance as yf
from config import allocations, initialNetWorth

# Download weekly data for all tickers
data = yf.download(list(allocations.keys()), period='15y', interval='1wk')['Close']
data = data.rename(columns={'ETH-USD': 'ETH'})
data = data.rename(columns={ticker: f'{ticker}$' for ticker in list(allocations.keys())})

# Initialize additional columns for position amount, position weight %, position weight % delta from previous close
for ticker in allocations.keys():
	data[f"{ticker}PosAmt"] = 0.0
	data[f"{ticker}PosWt%"] = 0.0
	data[f"{ticker}PosWtDeltaFromRebal$"] = 0.0
	data.at[data.index[0], f"{ticker}PosAmt"] = allocations[ticker] * initialNetWorth
	data.at[data.index[0], f"{ticker}PosWt%"] = allocations[ticker] * 100

data['netWorth$'] = 0.0
data['growth%'] = 0.0
data['action'] = ''
data['action'] = data['action'].astype('object')
data.at[data.index[0], 'netWorth$'] = initialNetWorth
data.at[data.index[0], 'growth%'] = 100.0

#rearrange columns ticker$, posamt, netWorth$, growth, poswt, poswtdelta, action (in one line)
data = data[[f"{i}$" for i in allocations] + [f"{i}PosAmt" for i in allocations] + ['netWorth$', 'growth%'] 
			+ [f"{i}PosWt%" for i in allocations] + [f"{i}PosWtDeltaFromRebal$" for i in allocations] + ['action']]

# Save data to CSV file
data.to_csv('marketData.csv')