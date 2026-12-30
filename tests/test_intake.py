import sys
import json
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).parents[1]/'src'/'handlers'))
from create_order import build_order_record,lambda_handler
class ConditionalFailure(Exception):
    response={'Error':{'Code':'ConditionalCheckFailedException'}}
class Table:
    def __init__(self):self.rows={}
    def put_item(self,Item,ConditionExpression):
        if Item['orderId'] in self.rows:raise ConditionalFailure()
        self.rows[Item['orderId']]=Item
    def get_item(self,Key,ConsistentRead):return {'Item':self.rows.get(Key['orderId'])}
class IntakeTests(unittest.TestCase):
    def setUp(self):self.payload={'customerId':'test','idempotencyKey':'one','items':[{'sku':'SKU-100','quantity':2,'unitPrice':.01}]}
    def test_server_prices(self):self.assertEqual(build_order_record(self.payload)['totalCents'],7998)
    def test_bad_inputs(self):
        for items in ([],[{'sku':'SKU-100','quantity':-5}],[{'sku':'SKU-100','quantity':True}],None):
            self.assertEqual(lambda_handler({**self.payload,'items':items},table=Table())['statusCode'],400)
        self.assertEqual(lambda_handler({'body':'{bad'},table=Table())['statusCode'],400)
    def test_retry_and_conflict(self):
        table=Table();self.assertEqual(lambda_handler(self.payload,table=table)['statusCode'],201)
        self.assertEqual(lambda_handler(self.payload,table=table)['statusCode'],200)
        self.payload['items'][0]['quantity']=3
        self.assertEqual(lambda_handler(self.payload,table=table)['statusCode'],409)
        self.assertEqual(len(table.rows),1)
