import base64
import datetime
import hashlib
import hmac
import json
import unittest
from unittest import mock

from froala_editor import S3

FIXED = datetime.datetime(2026, 3, 4, 10, 30, 0, tzinfo=datetime.timezone.utc)


class FixedDatetime(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return FIXED


def sign(key, msg):
    return hmac.new(key, msg.encode('utf-8'), hashlib.sha256).digest()


class S3HashTest(unittest.TestCase):

    def get_hash(self, region):
        config = {
            'bucket': 'my-bucket',
            'region': region,
            'keyStart': 'editor/',
            'acl': 'public-read',
            'accessKey': 'AKIDEXAMPLE',
            'secretKey': 'secret',
        }
        with mock.patch('froala_editor.s3.datetime.datetime', FixedDatetime):
            return S3.getHash(config)

    def test_signs_the_policy_with_aws_signature_v4(self):
        result = self.get_hash('eu-west-1')
        params = result['params']

        self.assertEqual(result['bucket'], 'my-bucket')
        self.assertEqual(result['region'], 's3-eu-west-1')
        self.assertEqual(result['keyStart'], 'editor/')
        self.assertEqual(params['x-amz-algorithm'], 'AWS4-HMAC-SHA256')
        self.assertEqual(params['x-amz-date'], '20260304T000000Z')
        self.assertEqual(params['x-amz-credential'], 'AKIDEXAMPLE/20260304/eu-west-1/s3/aws4_request')

        policy = json.loads(base64.b64decode(params['policy']))
        self.assertEqual(policy['expiration'], '2026-03-04T10:35:00.000Z')
        self.assertIn({'bucket': 'my-bucket'}, policy['conditions'])
        self.assertIn(['starts-with', '$key', 'editor/'], policy['conditions'])

        key = sign(b'AWS4secret', '20260304')
        for part in ('eu-west-1', 's3', 'aws4_request'):
            key = sign(key, part)
        expected = hmac.new(key, params['policy'].encode('utf-8'), hashlib.sha256).hexdigest()
        self.assertEqual(params['x-amz-signature'], expected)

    def test_s3_and_us_east_1_use_the_default_endpoint(self):
        for region in ('s3', 'us-east-1'):
            result = self.get_hash(region)
            self.assertEqual(result['region'], 's3')
            self.assertIn('/us-east-1/', result['params']['x-amz-credential'])


if __name__ == '__main__':
    unittest.main()
