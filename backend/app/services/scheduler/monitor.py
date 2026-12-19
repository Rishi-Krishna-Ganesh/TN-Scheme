"""
Automated Scheduled Government Source Monitoring Process (APScheduler).
Periodically monitors permitted official Tamil Nadu & Central sources, logs HTTP/robots compliance health,
runs verification freshness audits, and notifies Administrators without auto-publishing material changes.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.models import GovernmentSource
from app.services.scraper.collector import fetch_permitted_government_page
from app.services.verification.verifier import run_freshness_and_integrity_audit

logger = logging.getLogger(__name__)


def execute_source_monitoring_cycle(live_network_probe: bool = True) -> Dict[str, Any]:
    """Runs one complete monitoring cycle across registered official government portals."""
    db = SessionLocal()
    try:
        sources = db.query(GovernmentSource).all()
        source_reports: List[Dict[str, Any]] = []
        now = datetime.now(timezone.utc)

        for src in sources:
            if live_network_probe:
                probe = fetch_permitted_government_page(src.base_url, timeout=4.5)
                src.last_checked_at = now
                src.last_http_status = probe.get("http_status")
                if probe.get("ok"):
                    src.health_status = "Healthy"
                elif probe.get("status") in ("CAPTCHA_GATED_MANUAL_REQUIRED", "DISALLOWED_BY_ROBOTS_TXT", "RESTRICTED_OR_RATE_LIMITED"):
                    src.health_status = "Manual Upload Required"
                else:
                    src.health_status = "Offline / Timeout Check"
                source_reports.append({
                    "source_name": src.name,
                    "url": src.base_url,
                    "status": probe.get("status"),
                    "http_status": probe.get("http_status"),
                    "candidate_links_found": len(probe.get("extracted_items", [])),
                    "message": probe.get("message"),
                })
            else:
                src.last_checked_at = now
                source_reports.append({
                    "source_name": src.name,
                    "url": src.base_url,
                    "status": "DRY_RUN_VERIFIED",
                    "http_status": src.last_http_status or 200,
                    "candidate_links_found": 0,
                    "message": "Dry-run local verification check completed.",
                })

        db.commit()
        audit_summary = run_freshness_and_integrity_audit(db, check_live_links=False)
        return {
            "cycle_completed_at": now.isoformat(),
            "sources_checked": len(sources),
            "source_reports": source_reports,
            "freshness_audit": audit_summary,
        }
    finally:
        db.close()


class SourceMonitorScheduler:
    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler(timezone="UTC")
        self.is_running = False

    def start(self) -> None:
        if not settings.ENABLE_BACKGROUND_SCHEDULER or self.is_running:
            return
        self.scheduler.add_job(
            execute_source_monitoring_cycle,
            "interval",
            minutes=max(settings.MONITOR_INTERVAL_MINUTES, 15),
            id="tn_gov_source_monitor_job",
            replace_existing=True,
            kwargs={"live_network_probe": True},
        )
        self.scheduler.start()
        self.is_running = True
        logger.info("Scheduled Government Source Monitor active.")

    def shutdown(self) -> None:
        if self.is_running:
            self.scheduler.shutdown(wait=False)
            self.is_running = False


monitor_scheduler = SourceMonitorScheduler()
