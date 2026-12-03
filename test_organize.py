import unittest, tomllib, copy
from organize import plan,serialize,rules
class Tests(unittest.TestCase):
    def setUp(self):
        self.widget={'type':'widget','id':'widget1'}
        self.doc={'pull':{'snapshot':'pull-fake.plist'},'dock':{'items':['phone']},'pages':[{'items':[self.widget,'instagram','settings',{'type':'folder','name':'old','pages':[['chatgpt','unknown'],['altstore']]},'wallet','chrome',{'type':'webclip','id':'clip'}]}]}
        self.inv={'apps':[{'id':id,'name':name,'type':'app'} for id,name in [('phone','Phone'),('instagram','Instagram'),('settings','Settings'),('chatgpt','ChatGPT'),('unknown','Something new'),('altstore','AltStore'),('wallet','Wallet'),('chrome','Chrome'),('library','Netflix')]]}
    def test_rules(self): self.assertEqual(len(rules()[0]),17)
    def test_preserve_and_group(self):
        d,g,u=plan(self.doc,self.inv)
        self.assertEqual(d['dock'],self.doc['dock']); self.assertEqual(d['pull'],self.doc['pull']); self.assertEqual(d['pages'][0]['items'][0],self.widget)
        self.assertEqual(g['Social Media'],[('Instagram','instagram')]); self.assertEqual(g['iOS Lab'],[('AltStore','altstore')]); self.assertEqual(g['Artificial Intelligence'],[('ChatGPT','chatgpt')]); self.assertNotIn('library',serialize(d)); self.assertIn('unknown',serialize(d)); self.assertIn('wallet',serialize(d)); self.assertIn('clip',serialize(d)); self.assertEqual(tomllib.loads(serialize(d)),d)
    def test_no_mutation(self):
        old=copy.deepcopy(self.doc);plan(self.doc,self.inv);self.assertEqual(old,self.doc)
    def test_pagination(self):
        d=copy.deepcopy(self.doc); inv=copy.deepcopy(self.inv)
        d['pages']=[{'items':[f'app{i}' for i in range(12)]}]; names=['Facebook','Instagram','Snapchat','X','Threads','Reddit','TikTok','TruthSocial','Discord','Truth Social','TruthSocial','Facebook']
        inv['apps'] += [{'id':f'app{i}','name':name,'type':'app'} for i,name in enumerate(names)]
        out,g,_=plan(d,inv); self.assertEqual([len(p) for p in out['pages'][0]['items'][0]['pages']],[9,3])
    def test_actual_inventory_types(self):
        inv=copy.deepcopy(self.inv)
        for a in inv['apps']: a['type']='System' if a['id']=='chatgpt' else 'User'
        d,g,u=plan(self.doc,inv)
        self.assertEqual(g['Social Media'],[('Instagram','instagram')])
        self.assertEqual(g['Artificial Intelligence'],[('ChatGPT','chatgpt')])
    def test_exact_wallet_ids(self):
        doc={'pull':{'snapshot':'fake'},'dock':{'items':[]},'pages':[{'items':['com.apple.Passbook','org.toshi.distribution','com.niko.PocketWidgetsApp']}]}
        inv={'apps':[{'id':i,'name':n,'type':'User'} for i,n in [('com.apple.Passbook','Wallet'),('org.toshi.distribution','Wallet'),('com.niko.PocketWidgetsApp',' ' )]]}
        d,g,u=plan(doc,inv)
        self.assertEqual(len(g['Banking & Finance']),1)
        self.assertEqual(len(g['Investing & Trading']),1)
        self.assertEqual(len(g['Utilities & Creative']),1)
        self.assertFalse(u)
    def test_two_widget_compaction(self):
        w=[{'type':'widget','id':str(i)} for i in range(2)]
        doc={'pull':{'snapshot':'fake'},'dock':{'items':['phone']},'pages':[{'items':w+['com.apple.camera','a','b']},{'items':['c',{'type':'webclip','id':'x'}]}]}
        inv={'apps':[{'id':i,'name':n,'type':'User'} for i,n in [('a','Instagram'),('b','ChatGPT'),('c','AltStore'),('com.apple.camera','Camera')]]}
        d,g,u=plan(doc,inv)
        self.assertEqual(d['pages'][0]['items'][:2],w)
        self.assertEqual(len(d['pages'][0]['items']),5)
        self.assertEqual(len(d['pages']),2)
        self.assertFalse(u)
    def test_duplicate_fails(self):
        d=copy.deepcopy(self.doc);d['pages'][0]['items'].append('instagram')
        with self.assertRaises(ValueError): plan(d,self.inv)
    def test_unexpected_schema_fails(self):
        d=copy.deepcopy(self.doc);d['new']=True
        with self.assertRaises(ValueError): plan(d,self.inv)
if __name__=='__main__': unittest.main()
