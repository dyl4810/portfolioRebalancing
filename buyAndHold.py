import pandas as pd
from config import allocations, initialNetWorth

# Import marketData.csv as data in dataframe
data = pd.read_csv('marketData.csv', index_col=0, parse_dates=True)

# Calculate initial holdings based on allocations
initial_holdings = {instrument: allocation * initialNetWorth for instrument, allocation in allocations.items()}

# Add initial holding of each '<instrument>posAmt' in the first row
for instrument, amount in initial_holdings.items():
    data.at[data.index[0], instrument + 'posAmt'] = amount

# Fill '<instrument>posAmt' columns by updating holdings based on price changes
for instrument in allocations.keys():
	for i in range(1, len(data)):
		previous_value = data.at[data.index[i-1], instrument + 'posAmt']
		previous_price = data.at[data.index[i-1], instrument + '$']
		current_price = data.at[data.index[i], instrument + '$']
		current_value = previous_value * (current_price / previous_price)
		data.at[data.index[i], instrument + 'posAmt'] = current_value


# add 'netWorth$' column summing all '<instrument>posAmt' columns
data['netWorth$'] = data[[instrument + 'posAmt' for instrument in allocations.keys()]].sum(axis=1)

# add '%' of total holdings for each '<instrument>posWt%' column
for instrument in allocations.keys():
	data[instrument + 'posWt%'] = (data[instrument + 'posAmt'] / data['netWorth$']) * 100

# add 'growth%' column calculating total percentage change from initial investment
data['growth%'] = (data['netWorth$'] - initialNetWorth) / initialNetWorth * 100

# Save the updated dataframe to a new CSV file
data.to_csv('buyAndHoldData.csv')
