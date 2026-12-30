import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).parents[1]/'src'/'handlers'))
from process_order import lambda_handler
class ProcessingTests(unittest.TestCase):
    def test_insert_transitions_and_modify_ignored(self):
        class Table:
            calls=[]
            def update_item(self,**kwargs):self.calls.append(kwargs)
        table=Table();record={'dynamodb':{'Keys':{'orderId':{'S':'test'}}}}
        lambda_handler({'Records':[{**record,'eventName':'INSERT'},{**record,'eventName':'MODIFY'}]},table=table)
        self.assertEqual(len(table.calls),1)
        self.assertEqual(table.calls[0]['ConditionExpression'],'#s = :received')
    def test_duplicate_transition_safe(self):
        class Conflict(Exception):response={'Error':{'Code':'ConditionalCheckFailedException'}}
        class Table:
            def update_item(self,**kwargs):raise Conflict()
        self.assertTrue(lambda_handler({'Records':[{'eventName':'INSERT','dynamodb':{'Keys':{'orderId':{'S':'test'}}}}]},table=Table())['processed'])
