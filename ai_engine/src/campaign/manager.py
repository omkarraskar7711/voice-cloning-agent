"""
Campaign manager for voice calling campaigns.
"""

import logging
from typing import Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class CampaignManager:
    """
    Manage calling campaigns.
    
    Simplified version for MVP - stores config in memory.
    """
    
    def __init__(self):
        """Initialize campaign manager."""
        self.campaigns = {}
        self.default_product_info = {
            "name": "Premium Health Insurance",
            "price": "₹5,000/year",
            "benefits": [
                "Cashless hospitalization at 10,000+ hospitals",
                "No claim limit on treatments",
                "Free annual health checkup",
                "24/7 customer support",
                "30-day money-back guarantee"
            ],
            "description": "Comprehensive health coverage for you and your family"
        }
    
    def create_campaign(
        self,
        campaign_id: str,
        name: str,
        product_info: Optional[Dict] = None,
        csv_path: Optional[str] = None
    ) -> Dict:
        """
        Create a new campaign.
        
        Args:
            campaign_id: Unique campaign ID
            name: Campaign name
            product_info: Product details (optional, uses default if None)
            csv_path: Path to customer CSV
        
        Returns:
            Campaign configuration
        """
        campaign = {
            "campaign_id": campaign_id,
            "name": name,
            "product_info": product_info or self.default_product_info,
            "csv_path": csv_path,
            "status": "active",
            "calls_made": 0,
            "calls_answered": 0,
            "interested_count": 0,
            "not_interested_count": 0,
            "callback_count": 0
        }
        
        self.campaigns[campaign_id] = campaign
        logger.info(f"Created campaign: {campaign_id} - {name}")
        return campaign
    
    def get_campaign(self, campaign_id: str) -> Optional[Dict]:
        """Get campaign by ID."""
        return self.campaigns.get(campaign_id)
    
    def get_product_info(self, campaign_id: Optional[str] = None) -> Dict:
        """
        Get product info for campaign.
        
        Args:
            campaign_id: Campaign ID (optional, returns default if None)
        
        Returns:
            Product information dictionary
        """
        if campaign_id and campaign_id in self.campaigns:
            return self.campaigns[campaign_id]["product_info"]
        return self.default_product_info
    
    def update_stats(
        self,
        campaign_id: str,
        status: str
    ):
        """
        Update campaign statistics after a call.
        
        Args:
            campaign_id: Campaign ID
            status: Call result status
        """
        if campaign_id not in self.campaigns:
            return
        
        campaign = self.campaigns[campaign_id]
        campaign["calls_made"] += 1
        
        if status in ["interested", "not_interested", "callback"]:
            campaign["calls_answered"] += 1
            
            if status == "interested":
                campaign["interested_count"] += 1
            elif status == "not_interested":
                campaign["not_interested_count"] += 1
            elif status == "callback":
                campaign["callback_count"] += 1
        
        logger.info(f"Updated stats for campaign {campaign_id}: {status}")


# Global campaign manager instance
_campaign_manager: Optional[CampaignManager] = None


def get_campaign_manager() -> CampaignManager:
    """Get global campaign manager instance."""
    global _campaign_manager
    if _campaign_manager is None:
        _campaign_manager = CampaignManager()
    return _campaign_manager
