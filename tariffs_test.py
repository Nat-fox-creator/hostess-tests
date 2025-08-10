import pytest
from unittest.mock import patch
from tariffs import get_tariff_features
from database import get_conn

@pytest.fixture
def setup_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, tariff, channel_id) VALUES (?, ?, ?, ?)",
                   ('test_basic', 'Test Basic', 'basic', '-4729492384'))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, tariff, channel_id) VALUES (?, ?, ?, ?)",
                   ('test_advanced', 'Test Advanced', 'advanced', '-4729492384'))
    cursor.execute("INSERT OR REPLACE INTO restaurants (id, name, tariff, channel_id) VALUES (?, ?, ?, ?)",
                   ('test_premium', 'Test Premium', 'premium', '-4729492384'))
    conn.commit()
    yield
    cursor.execute("DELETE FROM restaurants WHERE id IN ('test_basic', 'test_advanced', 'test_premium')")
    conn.commit()
    conn.close()

def test_basic_tariff(setup_db):
    features = get_tariff_features('test_basic')
    assert features['price'] == 2500
    assert features['languages'] == ['ru']
    assert features['features'] == ['booking', 'basic_analytics']
    assert not features['general_360']
    assert not features['notifications']

def test_advanced_tariff(setup_db):
    features = get_tariff_features('test_advanced')
    assert features['price'] == 5000
    assert features['languages'] == ['ru', 'en']
    assert features['features'] == ['booking', 'basic_analytics', 'notifications']
    assert features['general_360']
    assert features['notifications']

def test_premium_tariff(setup_db):
    features = get_tariff_features('test_premium')
    assert features['price'] == 25000
    assert features['languages'] == ['ru', 'en', 'tr', 'de', 'ar', 'zh']
    assert features['features'] == ['booking', 'basic_analytics', 'notifications', 'tables_360']
    assert features['general_360']
    assert features['tables_360']
