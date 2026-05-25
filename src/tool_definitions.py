TOOL_DEFINITIONS = [
  {
    "name": "get_current_time",
    "description": "Get the current date and time. Use this when you need to calculate relative dates like 'last month', 'this week', 'yesterday', etc.",
    "input_schema": {
      "type": "object",
      "properties": {},
    }
  },
  {
    "name": "get_current_day",
    "description": "Get today's date. Use this when you need to know the current date to calculate date ranges.",
    "input_schema": {
      "type": "object",
      "properties": {},
    }
  },
  {
    "name": "get_transactions",
    "description": "Retrieve bank transactions with optional filtering by date range, amount, and transaction type. Returns a list of transaction records. Use this when the user wants to see specific transactions or a list of purchases.",
    "input_schema": {
      "type": "object",
      "properties": {
        "start_date": {
          "type": "string",
          "description": "Filter transactions from this date onwards (ISO format: YYYY-MM-DD). If not provided, uses earliest available date."
        },
        "end_date": {
          "type": "string",
          "description": "Filter transactions up to this date (ISO format: YYYY-MM-DD). If not provided, uses latest available date."
        },
        "min_amount": {
          "type": "number",
          "description": "Minimum transaction amount in dollars (absolute value). For example, 50 means transactions of $50 or more."
        },
        "max_amount": {
          "type": "number",
          "description": "Maximum transaction amount in dollars (absolute value). For example, 200 means transactions of $200 or less."
        },
        "details": {
          "type": "string",
          "enum": ["CREDIT", "DEBIT", "ALL"],
          "description": "Filter by transaction type. DEBIT for expenses/purchases, CREDIT for income/deposits, ALL for both. Defaults to ALL."
        },
        "category": {
            "type": "string",
            "enum": ["Groceries", "Dining", "Transport", "Entertainment", "Health", "Shopping", "Bills", "Education", "Income", "ATM/Cash", "Other"],
            "description": "Filter transactions by category. Use when the user asks about a specific type of spending."
        }
      }
    }
  },
  {
    "name": "get_spending_summary",
    "description": "Get aggregated spending statistics grouped by a specific column (e.g., by merchant, by transaction type, by date). Returns total spending, transaction counts, and averages for each group. Use this when the user asks about spending patterns, categories, or wants to see breakdowns.",
    "input_schema": {
      "type": "object",
      "properties": {
        "group_by": {
          "type": "string",
          "enum": ["Details", "Posting Date", "Description", "Type", "Category"],
          "description": "Column to group transactions by. 'Details' groups by CREDIT/DEBIT, 'Description' groups by merchant/payee, 'Type' groups by payment method, 'Posting Date' groups by date, 'Category' groups by the category of the transaction."
        },
        "start_date": {
          "type": "string",
          "description": "Filter transactions from this date onwards (ISO format: YYYY-MM-DD). If not provided, uses earliest available date."
        },
        "end_date": {
          "type": "string",
          "description": "Filter transactions up to this date (ISO format: YYYY-MM-DD). If not provided, uses latest available date."
        }
      },
      "required": ["group_by"]
    }
  },
  {
    "name": "search_transaction",
    "description": "Search for transactions by text query in the description field. Useful for finding transactions at specific merchants or with specific keywords. Case-insensitive search.",
    "input_schema": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "Search query to match against transaction descriptions. For example, 'Starbucks', 'Amazon', 'grocery', etc."
        }
      },
      "required": ["query"]
    }
  }
]
