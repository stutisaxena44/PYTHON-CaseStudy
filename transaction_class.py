class Transaction:
    """
    Represents a single bank transaction with basic attributes.
    """
    def __init__(self, date: str, amount: float, category: str, mode: str, balance: float = 0.0):
        self.date = date
        self.amount = float(amount)
        self.category = category
        self.mode = mode
        self.running_balance = balance 

    def __str__(self):
        return f"{self.date} | {self.category} | {self.amount:.2f} | Balance: {self.running_balance:.2f}"
    
    def to_dict(self):
        """Returns the transaction data as a dictionary."""
        return {
            'date': self.date,
            'amount': self.amount,
            'category': self.category,
            'mode': self.mode,
            'running_balance': self.running_balance,
        }