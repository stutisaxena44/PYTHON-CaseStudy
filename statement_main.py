import datetime
from account_statement_class import AccountStatement
import pandas as pd
import matplotlib.pyplot as plt

def create_visualizations(filtered_txns, period_label):
    df = pd.DataFrame([t.__dict__ for t in filtered_txns])

    # --- Pie Chart for Spending Categories (Debits) ---
    spending_df = df[df['amount'] < 0].copy()
    if not spending_df.empty:
        spending_df['abs_amount'] = spending_df['amount'].abs()
        category_spending = spending_df.groupby('category')['abs_amount'].sum()
        
        plt.figure(figsize=(8, 8))
        plt.pie(category_spending, labels=category_spending.index, autopct='%1.1f%%', startangle=90)
        plt.title(f'Spending Distribution by Category ({period_label})')
        
        # FIX: Save and close instead of showing to prevent script pause
        plt.savefig('spending_pie_chart.png') 
        plt.close() 

    # --- Line Chart for Running Balance Change ---
    if not df.empty:
        df['date'] = pd.to_datetime(df['date'])
        
        plt.figure(figsize=(10, 6))
        plt.plot(df['date'], df['running_balance'], marker='o', linestyle='-')
        plt.title(f'Running Balance Trend ({period_label})')
        plt.xlabel('Date')
        plt.ylabel('Balance')
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # FIX: Save and close instead of showing to prevent script pause
        plt.savefig('balance_line_chart.png')
        plt.close()


if __name__ == "__main__":
    start_date = "2025-01-01"
    end_date = "2025-01-31"

    generator = AccountStatement()
    generator.load_transactions_from_csv()

    summary, filtered_txns = generator.generate_statement(start_date, end_date)

    # Print Summary
    print("-" * 40)
    print("ACCOUNT SUMMARY:")
    print("-" * 40)
    print(f"Starting Balance: {summary['starting_balance']:,.2f}")
    print(f"Total Credits: {summary['total_credits']:,.2f}")
    print(f"Total Debits: {summary['total_debits']:,.2f}")
    print(f"Ending Balance: {summary['ending_balance']:,.2f}")

    # Print Transaction List
    print("\n--- TRANSACTION LIST ---")
    for t in filtered_txns:
        print(t)

    # 1. RUN VISUALIZATIONS (Modified to save/close charts)
    period_label = f"{start_date} to {end_date}"
    print(f"\n--- Generating Visualizations for {period_label} ---")
    create_visualizations(filtered_txns, period_label)

    # 2. CALL THE PDF EXPORT (This must run AFTER visualizations)
    generator.export_pdf(
        summary=summary, 
        output_filename="statement_minimal.pdf"
    )