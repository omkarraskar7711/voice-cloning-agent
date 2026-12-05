"""
CSV handler for customer data management.

Reads customer lists and updates call results.
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class CSVHandler:
    """Handle customer CSV operations."""
    
    @staticmethod
    def read_customers(csv_path: str) -> List[Dict]:
        """
        Read customers from CSV file.
        
        Expected columns:
        - customer_id
        - name
        - phone
        - language (optional, default: hindi)
        - product (optional)
        - status (optional, default: pending)
        - call_count (optional, default: 0)
        - last_call_date (optional)
        - next_call_date (optional)
        - response (optional)
        - sentiment (optional)
        - notes (optional)
        
        Returns:
            List of customer dictionaries
        """
        try:
            df = pd.read_csv(csv_path)
            
            # Ensure required columns
            required_cols = ['customer_id', 'name', 'phone']
            for col in required_cols:
                if col not in df.columns:
                    raise ValueError(f"Missing required column: {col}")
            
            # Add optional columns with defaults
            if 'language' not in df.columns:
                df['language'] = 'hindi'
            if 'status' not in df.columns:
                df['status'] = 'pending'
            if 'call_count' not in df.columns:
                df['call_count'] = 0
            if 'product' not in df.columns:
                df['product'] = ''
            if 'last_call_date' not in df.columns:
                df['last_call_date'] = ''
            if 'next_call_date' not in df.columns:
                df['next_call_date'] = ''
            if 'response' not in df.columns:
                df['response'] = ''
            if 'sentiment' not in df.columns:
                df['sentiment'] = ''
            if 'notes' not in df.columns:
                df['notes'] = ''
            
            customers = df.to_dict('records')
            logger.info(f"Loaded {len(customers)} customers from {csv_path}")
            return customers
            
        except Exception as e:
            logger.error(f"Failed to read CSV {csv_path}: {e}")
            raise
    
    @staticmethod
    def update_customer(
        csv_path: str,
        customer_id: str,
        updates: Dict
    ):
        """
        Update a customer record in CSV.
        
        Args:
            csv_path: Path to CSV file
            customer_id: Customer ID to update
            updates: Dictionary of fields to update
        """
        try:
            df = pd.read_csv(csv_path, dtype=str)  # Read all as strings
            
            # Find customer
            mask = df['customer_id'] == customer_id
            if not mask.any():
                logger.warning(f"Customer {customer_id} not found in CSV")
                return
            
            # Update fields
            for field, value in updates.items():
                if field in df.columns:
                    df.loc[mask, field] = str(value)
            
            # Save back to CSV
            df.to_csv(csv_path, index=False)
            logger.info(f"Updated customer {customer_id} in {csv_path}")
            
        except Exception as e:
            logger.error(f"Failed to update customer {customer_id}: {e}")
            raise
    
    @staticmethod
    def update_call_result(
        csv_path: str,
        customer_id: str,
        status: str,
        response: str,
        sentiment: str,
        notes: str = "",
        next_call_date: Optional[str] = None
    ):
        """
        Update CSV after a call.
        
        Args:
            csv_path: Path to CSV file
            customer_id: Customer ID
            status: New status (interested/not_interested/callback/etc)
            response: Customer response type
            sentiment: Detected sentiment
            notes: Additional notes
            next_call_date: Next callback date if applicable
        """
        updates = {
            'status': status,
            'response': response,
            'sentiment': sentiment,
            'last_call_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'notes': notes
        }
        
        # Increment call count
        try:
            df = pd.read_csv(csv_path)
            mask = df['customer_id'] == customer_id
            if mask.any():
                current_count = df.loc[mask, 'call_count'].values[0]
                updates['call_count'] = int(current_count) + 1
        except:
            updates['call_count'] = 1
        
        # Add next call date if callback
        if next_call_date:
            updates['next_call_date'] = next_call_date
        
        CSVHandler.update_customer(csv_path, customer_id, updates)
    
    @staticmethod
    def get_pending_customers(csv_path: str, limit: Optional[int] = None) -> List[Dict]:
        """
        Get customers with pending status.
        
        Args:
            csv_path: Path to CSV file
            limit: Max number of customers to return
        
        Returns:
            List of pending customers
        """
        try:
            df = pd.read_csv(csv_path)
            
            # Filter pending
            pending_df = df[df['status'] == 'pending']
            
            if limit:
                pending_df = pending_df.head(limit)
            
            customers = pending_df.to_dict('records')
            logger.info(f"Found {len(customers)} pending customers")
            return customers
            
        except Exception as e:
            logger.error(f"Failed to get pending customers: {e}")
            return []
    
    @staticmethod
    def get_callback_customers(csv_path: str) -> List[Dict]:
        """
        Get customers scheduled for callback.
        
        Returns customers where:
        - status = 'callback'
        - next_call_date <= now
        """
        try:
            df = pd.read_csv(csv_path)
            
            # Filter callbacks
            callback_df = df[df['status'] == 'callback']
            
            # Check if next_call_date is due
            now = datetime.now()
            due_callbacks = []
            
            for _, row in callback_df.iterrows():
                if pd.notna(row.get('next_call_date')):
                    try:
                        next_date = pd.to_datetime(row['next_call_date'])
                        if next_date <= now:
                            due_callbacks.append(row.to_dict())
                    except:
                        pass
            
            logger.info(f"Found {len(due_callbacks)} callback customers due")
            return due_callbacks
            
        except Exception as e:
            logger.error(f"Failed to get callback customers: {e}")
            return []
    
    @staticmethod
    def create_sample_csv(csv_path: str, num_customers: int = 10):
        """
        Create a sample CSV for testing.
        
        Args:
            csv_path: Path to create CSV
            num_customers: Number of sample customers
        """
        customers = []
        for i in range(1, num_customers + 1):
            customers.append({
                'customer_id': f'C{i:03d}',
                'name': f'Customer {i}',
                'phone': f'+9198765432{i:02d}',
                'language': 'hindi' if i % 2 == 0 else 'english',
                'product': 'health_insurance',
                'status': 'pending',
                'call_count': 0,
                'last_call_date': '',
                'next_call_date': '',
                'response': '',
                'sentiment': '',
                'notes': ''
            })
        
        df = pd.DataFrame(customers)
        # Ensure string types for text columns
        df['response'] = df['response'].astype(str)
        df['sentiment'] = df['sentiment'].astype(str)
        df['notes'] = df['notes'].astype(str)
        df['last_call_date'] = df['last_call_date'].astype(str)
        df['next_call_date'] = df['next_call_date'].astype(str)
        
        df.to_csv(csv_path, index=False)
        logger.info(f"Created sample CSV with {num_customers} customers: {csv_path}")
