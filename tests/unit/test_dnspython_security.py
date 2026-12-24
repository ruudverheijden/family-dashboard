"""Guard the dnspython fix for CVE-2026-128089 without network access."""

import dns.exception
import dns.rdata
import pytest


def test_wks_rejects_out_of_range_service_number():
    # Test the first invalid value without causing excessive memory allocation.
    with pytest.raises(dns.exception.SyntaxError):
        dns.rdata.from_text("IN", "WKS", "192.0.2.1 17 65536")


def test_wks_accepts_maximum_valid_service_number():
    record = dns.rdata.from_text("IN", "WKS", "192.0.2.1 17 65535")
    assert len(record.bitmap) == 8192
    assert record.bitmap[-1] == 1
