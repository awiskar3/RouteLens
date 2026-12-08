from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.schemas.common import DataSource
from app.schemas.events import BgpEventResponse


def demo_events() -> list[BgpEventResponse]:
    now = datetime.now(timezone.utc)
    rows = [("ris01", 174, "103.1.0.0/16", "announce", 6453, [174, 6453]), ("ris02", 3356, "104.16.0.0/12", "announce", 13335, [3356, 13335]), ("ris03", 7922, "45.12.128.0/17", "withdraw", None, None)]
    return [BgpEventResponse(id=uuid4(), observed_at=now - timedelta(seconds=i * 27), collector=collector, peer_asn=peer, prefix=prefix, event_type=kind, origin_asn=origin, as_path=path, source=DataSource.demo) for i, (collector, peer, prefix, kind, origin, path) in enumerate(rows)]
