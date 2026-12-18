"""Shared test setup. Every test gets the mock API, so the live account is not changed."""
import time

import pytest
import requests

from mock_api import MockApi


@pytest.fixture(autouse=True)
def api(monkeypatch):
    mock = MockApi()
    monkeypatch.setattr(requests.Session, "request",
                        lambda session, method, url, **kw: mock.request(session, method, url, **kw))
    monkeypatch.setattr(time, "sleep", lambda seconds: None)
    monkeypatch.setenv("HUBSPOT_TOKEN", "test-token")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    return mock


@pytest.fixture
def lead():
    return {"first_name": "Mia", "last_name": "Sample",
            "email": "mia@bakery.example.com", "phone": "+12025550101",
            "company": "Bright Bakery", "domain": "bakery.example.com",
            "message": "We need this now."}
