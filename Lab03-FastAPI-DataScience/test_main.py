from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home_and_health():
    assert client.get('/').status_code == 200
    assert client.get('/health').json() == {'status': 'ok'}


def test_analysis_summary_and_weakest_subject():
    response = client.post('/analyze', json={'records': [
        {'subject': 'Math', 'mark': 75}, {'subject': 'Stats', 'mark': 50}, {'subject': 'Python', 'mark': 95}
    ]})
    assert response.status_code == 200
    assert response.json()['mean_mark'] == 73.33
    assert response.json()['weakest_subjects'] == ['Stats']


def test_invalid_mark_is_rejected():
    response = client.post('/analyze', json={'records': [{'subject': 'Math', 'mark': 120}]})
    assert response.status_code == 422


def test_empty_records_are_rejected():
    assert client.post('/analyze', json={'records': []}).status_code == 422


def test_csv_sample_analysis():
    response = client.post('/analyze/csv')
    assert response.status_code == 200
    assert response.json()['record_count'] == 4
