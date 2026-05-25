from datetime import datetime
import os

TRANSACTIONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'transactions')

def parse_date_arg(date_arg):
    if date_arg is None:
        return None
    if isinstance(date_arg, datetime):
        return date_arg
    if isinstance(date_arg, str):
        try:
            return datetime.fromisoformat(date_arg.replace('Z', '+00:00'))
        except ValueError:
            try:
                return datetime.strptime(date_arg, "%Y-%m-%d")
            except ValueError:
                raise ValueError(f"Cannot parse date: {date_arg}")
    return date_arg

def get_latest_csv() -> str:
    csvs = sorted(
        [f for f in os.listdir(TRANSACTIONS_DIR) if f.lower().endswith('.csv')],
        key=lambda f: os.path.getmtime(os.path.join(TRANSACTIONS_DIR, f)),
        reverse=True
    )
    if not csvs:
        raise FileNotFoundError(f"No CSV files found in {TRANSACTIONS_DIR}")
    return os.path.join(TRANSACTIONS_DIR, csvs[0])