import os
import tempfile
import pytest
from app import app, init_db, DB

@pytest.fixture
def client():
    # Use a temporary database for testing
    db_fd, db_path = tempfile.mkstemp()
    app.config['TESTING'] = True
    app.config['DATABASE'] = db_path
    with app.test_client() as client:
        with app.app_context():
            # Initialize the temporary database
            init_db()
        yield client
    os.close(db_fd)
    os.unlink(db_path)

def test_create_profile_without_image(client):
    response = client.post('/new', data={
        'name': 'Test User',
        'about': 'Just a test.'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Test User' in response.data
    assert b'Just a test.' in response.data
