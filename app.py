from flask import Flask, jsonify, render_template
import pandas as pd

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('compare_strategies.html')

@app.route('/api/compare_strategies')
def api_compare_strategies():
    # Read CSVs
    buy = pd.read_csv('buyAndHoldData.csv')
    reb = pd.read_csv('rebalanceStrategyOutput.csv')
    # Find date and newtWorth$ columns
    buy_date_col = [c for c in buy.columns if 'date' in c.lower()][0]
    reb_date_col = [c for c in reb.columns if 'date' in c.lower()][0]
    buy_total_col = [c for c in buy.columns if 'networth' in c.lower() and '$' in c][0]
    reb_total_col = [c for c in reb.columns if 'networth' in c.lower() and '$' in c][0]
    # Prepare data for chart
    buy_data = {'dates': buy[buy_date_col].astype(str).tolist(), 'values': buy[buy_total_col].tolist()}
    reb_data = {'dates': reb[reb_date_col].astype(str).tolist(), 'values': reb[reb_total_col].tolist()}
    return jsonify({'buy': buy_data, 'rebalance': reb_data})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
