import tempfile
import unittest
from pathlib import Path
from app import create_app, validate

SAMPLE = dict(name='Python Programming', description='Learn Python', target_completion_date='2027-01-30', status='Not Started')

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'courses.json'
        self.client = create_app(self.path).test_client()

    def create(self, **changes):
        return self.client.post('/api/courses', json={**SAMPLE, **changes})

    def test_crud(self):
        self.assertEqual(self.client.get('/api/courses').json, [])
        created = self.create()
        self.assertEqual(created.status_code, 201)
        item = created.json
        url = f"/api/courses/{item['id']}"
        self.assertEqual(self.client.get(url).json, item)
        updated = self.client.put(url, json={**SAMPLE, 'status': 'Completed'})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json['status'], 'Completed')
        self.assertEqual(updated.json['created_at'], item['created_at'])
        self.assertEqual(self.client.delete(url).status_code, 200)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get('/api/courses').json, [])

    def test_persistence(self):
        item = self.create().json
        other = create_app(self.path).test_client()
        self.assertEqual(other.get('/api/courses').json, [item])

    def test_validation(self):
        for changes in ({'name': ' '}, {'status': 'Invalid'}, {'target_completion_date': '2027-02-30'}, {'description': 42}, {'name': 'x'*161}):
            with self.subTest(changes=changes):
                self.assertEqual(self.create(**changes).status_code, 400)
        self.assertEqual(self.client.post('/api/courses', json={}).status_code, 400)
        self.assertEqual(self.client.post('/api/courses', data='{', content_type='application/json').status_code, 400)
        self.assertEqual(self.client.get('/api/courses').json, [])

    def test_missing_and_invalid_update(self):
        self.assertEqual(self.client.put('/api/courses/999', json=SAMPLE).status_code, 404)
        self.assertEqual(self.client.delete('/api/courses/999').status_code, 404)
        item = self.create().json
        url = f"/api/courses/{item['id']}"
        self.assertEqual(self.client.put(url, json={}).status_code, 400)
        self.assertEqual(self.client.get(url).json, item)

    def test_search_and_stats(self):
        self.create()
        self.create(name='JavaScript', description='Web development', status='Completed')
        self.assertEqual(len(self.client.get('/api/courses?q=PYTHON').json), 1)
        stats = self.client.get('/api/courses/stats').json
        self.assertEqual(stats['total'], 2)
        self.assertEqual(stats['by_status']['Completed'], 1)
        self.assertEqual(self.client.get('/api/stats').json, stats)

    def test_cors(self):
        response = self.client.options('/api/courses', headers={'Origin': 'http://localhost:8000', 'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'Content-Type'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Access-Control-Allow-Origin'], 'http://localhost:8000')
        self.assertIn('POST', response.headers['Access-Control-Allow-Methods'])

    def test_dashboard_and_errors(self):
        with self.client.get('/') as response:
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'CodeCraftHub', response.data)
        self.assertEqual(self.client.get('/missing').status_code, 404)
        self.assertEqual(self.client.patch('/api/courses').status_code, 405)

if __name__ == '__main__':
    unittest.main()
