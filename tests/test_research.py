import unittest
from datetime import date,timedelta
from dataclasses import replace
from jackpot.research import Bar,index_bars,simulate,features,signal,metrics

class TestResearch(unittest.TestCase):
    def setUp(self):
        d=date(2025,1,6)
        self.bars=[Bar(d+timedelta(days=i),"NSE","NIFTY",date(2025,1,20),25000,"CE",100,110,90,100,100,100,25000,25) for i in range(5)]
    def run_case(self,bars,**kw):
        by,dates=index_bars(bars)
        return simulate(bars[0],by,dates[bars[0].market],horizon=2,slip=0,cost_pct=0,**kw)
    def test_gap_stop(self):
        b=self.bars.copy(); b[2]=replace(b[2],open=30,low=25,high=50,close=40)
        r=self.run_case(b)
        self.assertEqual(r["reason"],"gap_stop")
        self.assertAlmostEqual(r["net_return"],-.7)
    def test_ambiguous_stop_first(self):
        b=self.bars.copy(); b[2]=replace(b[2],low=60,high=180)
        self.assertEqual(self.run_case(b)["reason"],"stop")
    def test_no_same_session_target(self):
        b=self.bars.copy(); b[1]=replace(b[1],high=300)
        self.assertEqual(self.run_case(b)["reason"],"time_exit")
    def test_exact_strike_missing(self):
        b=self.bars.copy(); b[2]=replace(b[2],strike=25100)
        self.assertEqual(self.run_case(b)["status"],"censored")
    def test_target(self):
        b=self.bars.copy(); b[2]=replace(b[2],high=160)
        self.assertAlmostEqual(self.run_case(b)["net_return"],.5)
    def test_missing_tail(self):
        self.assertEqual(self.run_case(self.bars[:3])["status"],"censored")
    def test_warmup(self):
        self.assertIsNone(features([100]*20))
    def test_metrics_empty(self):
        self.assertIsNone(metrics([],100000)["win_rate"])
if __name__=="__main__": unittest.main()
