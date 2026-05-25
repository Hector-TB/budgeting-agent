from typing import Optional, List
from enum import Enum
from datetime import datetime

from config.helpers import parse_date_arg

# class Columns(Enum):
#     DETAILS = 'Details'
#     DATE = 'Posting date'
#     DESCRIPTION = 'Description'
#     AMOUNT = 'Amount'
#     TYPE = 'Type'
#     BALANCE = 'Balance' 

# class TransactionType(Enum):
#     CREDIT = "CREDIT"
#     DEBIT = "DEBIT"
#     ALL = "ALL"

class Tools:
    def __init__(self, bank_activity_df):
        self.bank_activity_df = bank_activity_df
        self.earliest_date = self.bank_activity_df['Posting Date'].min()
        self.latest_date = self.bank_activity_df['Posting Date'].max()

    def get_current_time(self):
        now = datetime.now()
        return f"Current time: {now.strftime('%I:%M:%S %p on %A, %B %d, %Y')}"


    def get_current_day(self):
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}"

    def get_transactions(
            self, 
            start_date: Optional[datetime] = None, 
            end_date: Optional[datetime] = None, 
            min_amount: Optional[float] = None, 
            max_amount: Optional[float] = None,
            details: str = 'ALL',
            category: Optional[str] = None
        ) -> List[dict]:
        start_date = parse_date_arg(start_date)
        end_date = parse_date_arg(end_date)
        if start_date is None:
            start_date = self.earliest_date
        if end_date is None:
            end_date = self.latest_date
        
        df = self.bank_activity_df.copy()

        if details != 'ALL':
            df = df[df['Details'] == details]
        
        df = df.loc[
            (df['Posting Date'] >= start_date) & (df['Posting Date'] <= end_date)
        ]

        if min_amount is not None:
            df = df.loc[df['Amount'].abs() >= min_amount]
        if max_amount is not None:
            df = df.loc[df['Amount'].abs() <= max_amount]
        
        if category is not None:
            df = df[df['Category'] == category]
        
        return df.to_json(orient='records', indent=2)

    def get_spending_summary(
            self,
            group_by: str,
            start_date: Optional[datetime] = None, 
            end_date: Optional[datetime] = None
        ) -> dict:
        start_date = parse_date_arg(start_date)
        end_date = parse_date_arg(end_date)
        if start_date is None:
            start_date = self.earliest_date or datetime.now()
        if end_date is None:
            end_date = self.latest_date or datetime.now()
        period = f'{start_date.strftime("%Y-%m-%d")} to {end_date.strftime("%Y-%m-%d")}'

        df = self.bank_activity_df.copy()

        df = df.loc[
            (df['Posting Date'] >= start_date) & (df['Posting Date'] <= end_date)
        ]

        grouped_df = df.groupby(group_by).agg({
            'Amount': ['sum', 'count', 'mean']
        }).reset_index()
        grouped_df.columns = [group_by, 'amount', 'count', 'avg_transaction']
        breakdown = grouped_df.to_dict('records')

        return {
            "total_spending": df['Amount'].sum(),
            "period": period,
            "breakdown": breakdown
        }
    
    def search_transaction(self, query: str) -> List[dict]:
        df = self.bank_activity_df.copy()
        return df[
            df['Description'].str.contains(query, case=False, na=False)
        ].to_dict('records')
