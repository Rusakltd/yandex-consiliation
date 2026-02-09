import os
import json
import io
import csv

from dotenv import load_dotenv

from datetime import datetime
from dateutil.relativedelta import relativedelta

from api_lib.api_functions import YandexDirect as yd
from api_lib.api_functions import YandexMessengerBot

## Get env variables
load_dotenv()
token = os.getenv("YANDEX_TOKEN")
yam_token = os.getenv("YAM_TOKEN")

## Create dates
now = datetime.now()
previous_month = now - relativedelta(months=1)
formatted_date = previous_month.strftime("%B-%Y")

## Load accounts from json
script_dir = os.path.dirname(os.path.abspath(__file__))
logins_path = os.path.join(script_dir, 'logins2.json')
with open(logins_path, 'r') as f:
    accounts_tokens = json.load(f)

## Create messenger bot instance
chat_id_ya = 'aleksey.rusakov@astrum.team'
ya_bot = YandexMessengerBot(yam_token, chat_id_ya)

## Yandex Export
yad = yd(token)
results = yad.get_accounts_reconcile_with_commission(
    accounts_dict=accounts_tokens,
    date_range="LAST_MONTH"
)

csv_buffer = io.StringIO()
writer = csv.writer(csv_buffer)
writer.writerow([
    "login",
    "excluded_sum",
    "commission_sum",
    "total_spend",
    "search_spend",
    "rsy_outside_rf_spend"
])

for account in results:
    writer.writerow([
        account["login"],
        f"{account['excluded_sum']:.2f}",
        f"{account['commission_sum']:.2f}",
        f"{account['total_spend']:.2f}",
        f"{account['search_spend']:.2f}",
        f"{account['rsy_outside_rf_spend']:.2f}"
    ])

csv_data = csv_buffer.getvalue().encode("utf-8")
filename = f"reconcile_commission_{formatted_date}.csv"
ya_bot.send_file(csv_data, filename=filename)
