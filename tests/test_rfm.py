import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'src'))
from rfm import load,rfm
def test_totals():
 df=load();_,out=rfm(df)
 assert out.frequencia.sum()==df.order_id.nunique()
 assert abs(out.monetario.sum()-df.payment_value.sum())<.01
 assert out.segmento.notna().all() and out.recencia_dias.min()>=1
