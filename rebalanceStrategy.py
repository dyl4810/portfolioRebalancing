import pandas as pd
from config import allocations, initialNetWorth, rebalanceTriggerPercent

# Import marketData.csv as data and manipulate it
data = pd.read_csv('marketData.csv', index_col=0, parse_dates=True)

instruments = list(allocations.keys())

# price of each instrument in dict after rebalance
initial_prices = {instrument: data.iloc[0][f'{instrument}$'] for instrument in instruments}

# loop through each row in data dataframe starting from the second row
for date, row in data.iloc[1:].iterrows():
	prevRow = data.iloc[data.index.get_loc(date) - 1]
	currentRow = row.copy()

	for instrument in instruments:
		currentRow[f"{instrument}PosAmt"] = currentRow[f"{instrument}$"]/prevRow[f"{instrument}$"] * prevRow[f"{instrument}PosAmt"]
	currentRow['netWorth$'] = sum(currentRow[f"{instrument}PosAmt"] for instrument in instruments)
	currentRow['growth%'] = (currentRow['netWorth$'] - initialNetWorth) / initialNetWorth * 100	

	for instrument in instruments:
		currentRow[f"{instrument}PosWt%"] = (currentRow[f"{instrument}PosAmt"] / currentRow['netWorth$']) * 100
		currentRow[f"{instrument}PosWtDeltaFromRebal$"] = (currentRow[f"{instrument}$"] - initial_prices[instrument]) / initial_prices[instrument] * 100

	# if any instrumentPosWtDelta >= rebalanceTriggerPercent, rebalance portfolio to initial allocations from current total$
	if any(currentRow[f"{instrument}PosWtDeltaFromRebal$"] >= rebalanceTriggerPercent for instrument in instruments):

		currentRow['action'] = 'Rebalance Trigger: ' # initialize action string
		
		for instrument in instruments:
			# update action string with instruments that triggered rebalance
			if currentRow[f"{instrument}PosWtDeltaFromRebal$"] >= rebalanceTriggerPercent:
				currentRow['action'] += f"{instrument}({currentRow[f'{instrument}PosWtDeltaFromRebal$']:.2f}%), "

			# rebalance all instruments to initial allocations from current netWorth
			currentRow[f"{instrument}PosAmt"] = allocations[instrument] * currentRow['netWorth$']
			currentRow[f"{instrument}PosWtDeltaFromRebal$"] = 0.0
			currentRow[f"{instrument}PosWt%"] = allocations[instrument] * 100

		# after rebalancing, reset initial prices to current prices
		for instrument in instruments:
			initial_prices[instrument] = currentRow[f"{instrument}$"]
			
	# replace current row in dataframe with added columns if matching columns does not exist, append the columns
	data.loc[date] = currentRow


# save dataframe to new csv file
data.to_csv('rebalanceStrategyOutput.csv')

