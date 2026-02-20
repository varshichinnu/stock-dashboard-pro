import schedule
import time
from load_data import insert_prices
from load_metrics import generate_metrics

def job():
    print("Updating stock data...")
    insert_prices("RELIANCE.NS")
    generate_metrics("RELIANCE.NS")
    print("Done!")

# Run everyday at 6 PM
schedule.every().day.at("18:00").do(job)

while True:
    schedule.run_pending()
    time.sleep(1)