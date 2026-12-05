"""Create sample customer CSV for testing."""

import sys
sys.path.insert(0, '.')

from src.campaign.csv_handler import CSVHandler

# Create sample CSV
csv_path = "customers_sample.csv"
CSVHandler.create_sample_csv(csv_path, num_customers=20)

print(f"\n✅ Sample CSV created: {csv_path}")
print("\nSample customers:")
print("  - 20 customers ready to call")
print("  - Mix of Hindi and English speakers")
print("  - All status = 'pending'")
print(f"\nUse this CSV path in your campaign: {csv_path}")
