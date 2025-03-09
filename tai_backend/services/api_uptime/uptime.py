from datetime import datetime, UTC, timedelta
import logging
from typing import List, Dict, Optional
from collections import defaultdict
from tai_backend.services.database import DatabaseService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class UptimeCalculator:
    def __init__(self, db_service: DatabaseService):
        self.db_service = db_service

    def fetch_api_logs(self, start_time: datetime, end_time: datetime, api_key_id: Optional[str] = None) -> List[Dict]:
        """Fetch API request logs from Supabase for a given time range and optional API key."""
        query = (
            self.db_service.client.table("ApiRequest")
            .select("api_key_id", "request_timestamp", "status_code", "response_time_ms", "endpoint")
            .gte("request_timestamp", start_time.isoformat())
            .lte("request_timestamp", end_time.isoformat())
            .order("request_timestamp", desc=False)  # Oldest to newest
        )
        if api_key_id:
            query = query.eq("api_key_id", api_key_id)
        return query.execute().data

    def calculate_uptime_per_api_key(self, start_time: datetime, end_time: datetime, downtime_threshold: timedelta = timedelta(minutes=5)) -> Dict[str, float]:
        """Calculate API uptime percentage per API key based on logs."""
        # Fetch all logs
        logs = self.fetch_api_logs(start_time, end_time)
        if not logs:
            logger.warning("No logs found for the given time range.")
            return {}

        # Group logs by api_key_id
        logs_by_key = defaultdict(list)
        for log in logs:
            api_key_id = log["api_key_id"]
            if api_key_id:  # Skip if null
                logs_by_key[api_key_id].append(log)

        # Total observation period
        total_time = (end_time - start_time).total_seconds()
        if total_time <= 0:
            logger.error("Invalid time range: end_time must be after start_time")
            return {}

        # Calculate uptime for each API key
        uptime_results = {}
        for api_key_id, key_logs in logs_by_key.items():
            downtime_seconds = 0
            previous_time = start_time

            for log in key_logs:
                current_time = datetime.fromisoformat(log["request_timestamp"].replace("Z", "+00:00"))
                status_code = log["status_code"]

                # Check gap since last request
                gap = (current_time - previous_time).total_seconds()
                if gap > downtime_threshold.total_seconds():
                    downtime_seconds += gap

                # Check if current request indicates downtime
                if status_code >= 500:
                    downtime_seconds += log["response_time_ms"] / 1000  # Minimal impact

                previous_time = current_time

            # Check final gap to end_time
            final_gap = (end_time - previous_time).total_seconds()
            if final_gap > downtime_threshold.total_seconds():
                downtime_seconds += final_gap

            # Calculate uptime
            uptime_seconds = total_time - downtime_seconds
            uptime_percentage = (uptime_seconds / total_time) * 100 if total_time > 0 else 0.0
            uptime_results[api_key_id] = uptime_percentage

            logger.info(f"API Key: {api_key_id}, Total time: {total_time}s, Downtime: {downtime_seconds}s, Uptime: {uptime_percentage:.2f}%")

        return uptime_results

    def calculate_uptime_for_api_key(self, api_key_id: str, start_time: datetime, end_time: datetime, downtime_threshold: timedelta = timedelta(minutes=5)) -> float:
        """Calculate uptime for a specific API key."""
        logs = self.fetch_api_logs(start_time, end_time, api_key_id)
        if not logs:
            logger.warning(f"No logs found for API key {api_key_id} in the given time range.")
            return 0.0

        total_time = (end_time - start_time).total_seconds()
        if total_time <= 0:
            logger.error("Invalid time range: end_time must be after start_time")
            return 0.0

        downtime_seconds = 0
        previous_time = start_time

        for log in logs:
            current_time = datetime.fromisoformat(log["request_timestamp"].replace("Z", "+00:00"))
            status_code = log["status_code"]

            gap = (current_time - previous_time).total_seconds()
            if gap > downtime_threshold.total_seconds():
                downtime_seconds += gap

            if status_code >= 500:
                downtime_seconds += log["response_time_ms"] / 1000

            previous_time = current_time

        final_gap = (end_time - previous_time).total_seconds()
        if final_gap > downtime_threshold.total_seconds():
            downtime_seconds += final_gap

        uptime_seconds = total_time - downtime_seconds
        uptime_percentage = (uptime_seconds / total_time) * 100 if total_time > 0 else 0.0
        logger.info(f"API Key: {api_key_id}, Total time: {total_time}s, Downtime: {downtime_seconds}s, Uptime: {uptime_percentage:.2f}%")
        return uptime_percentage