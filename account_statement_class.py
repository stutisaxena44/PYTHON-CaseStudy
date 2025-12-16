from fpdf import FPDF
import json
import csv
from transaction_class import Transaction
import pandas as pd
import matplotlib.pyplot as plt

class AccountStatement:
    def __init__(self, open_account_file='account.json'):
        with open(open_account_file, 'r') as f:
            self.customer_details = json.load(f)
        self.initial_balance = self.customer_details.get("initial_balance", 0.0)
        self.transactions = []

    def load_transactions_from_csv(self, csv_file='transactions.csv'):
        with open(csv_file, newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                t = Transaction(
                    date=row['date'],
                    amount=float(row['amount']),
                    category=row['category'],
                    mode=row['mode']
                )
                self.transactions.append(t)
        
        self.transactions.sort(key=lambda t: t.date)
        self._calculate_running_balance()

    def _calculate_running_balance(self):
        current_balance = self.initial_balance
        for t in self.transactions:
            current_balance += t.amount
            t.running_balance = current_balance

    def generate_statement(self, start_date, end_date):
        filtered_txns = [
            t for t in self.transactions 
            if start_date <= t.date <= end_date
        ]

        total_credits = sum(t.amount for t in filtered_txns if t.amount > 0)
        total_debits = sum(t.amount for t in filtered_txns if t.amount < 0)
        
        starting_balance = self.initial_balance
        if filtered_txns:
            first_txn = filtered_txns[0]
            # Calculate the balance *before* the first transaction in the filtered set
            starting_balance = first_txn.running_balance - first_txn.amount
        
        ending_balance = starting_balance + total_credits + total_debits

        summary = {
            "starting_balance": starting_balance,
            "total_credits": total_credits,
            "total_debits": total_debits,
            "ending_balance": ending_balance
        }
        
        return summary, filtered_txns

    def export_pdf(self, summary, output_filename="statement_minimal.pdf"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, txt="ACCOUNT STATEMENT SUMMARY", ln=True, align='C')
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 5, txt=" ", ln=True, border=0)

        pdf.set_font('Arial', 'B', 12)
        pdf.cell(80, 7, txt="STARTING BALANCE:", border=0)
        pdf.cell(0, 7, txt=f"{summary['starting_balance']:,.2f}", ln=True)

        pdf.cell(80, 7, txt="TOTAL CREDITS:", border=0)
        pdf.cell(0, 7, txt=f"{summary['total_credits']:,.2f}", ln=True)

        pdf.cell(80, 7, txt="TOTAL DEBITS:", border=0)
        pdf.cell(0, 7, txt=f"{summary['total_debits']:,.2f}", ln=True)

        pdf.set_font('Arial', 'B', 12)
        pdf.cell(80, 7, txt="ENDING BALANCE:", border=0)
        pdf.cell(0, 7, txt=f"{summary['ending_balance']:,.2f}", ln=True)

        pdf.output(output_filename)
        print(f"✅ Minimal Statement exported to: {output_filename}")


