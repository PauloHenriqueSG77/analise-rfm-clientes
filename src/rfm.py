import sqlite3, pathlib
import pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=pathlib.Path('/tmp/olist')
def load():
 orders=pd.read_csv(DATA/'olist_orders_dataset.csv',parse_dates=['order_purchase_timestamp'])
 customers=pd.read_csv(DATA/'olist_customers_dataset.csv')
 payments=pd.read_csv(DATA/'olist_order_payments_dataset.csv')
 delivered=orders[orders.order_status=='delivered'].copy()
 pay=payments.groupby('order_id',as_index=False).payment_value.sum()
 df=delivered.merge(customers[['customer_id','customer_unique_id']],on='customer_id').merge(pay,on='order_id')
 return df
def rfm(df):
 ref=df.order_purchase_timestamp.max()+pd.Timedelta(days=1)
 out=df.groupby('customer_unique_id').agg(recencia_dias=('order_purchase_timestamp',lambda s:(ref-s.max()).days),frequencia=('order_id','nunique'),monetario=('payment_value','sum')).reset_index()
 # scores 1-5; frequency mostly 1 in Olist, use explicit bands
 out['r_score']=pd.qcut(out.recencia_dias.rank(method='first'),5,labels=[5,4,3,2,1]).astype(int)
 out['f_score']=out.frequencia.clip(upper=5)
 out['m_score']=pd.qcut(out.monetario.rank(method='first'),5,labels=[1,2,3,4,5]).astype(int)
 def seg(r):
  if r.frequencia>=2 and r.r_score>=4 and r.m_score>=4:return 'Campeões'
  if r.frequencia>=2 and r.r_score>=3:return 'Fiéis'
  if r.r_score==5 and r.frequencia==1:return 'Novos'
  if r.r_score>=4 and r.m_score>=4:return 'Potenciais valiosos'
  if r.r_score<=2 and r.m_score>=4:return 'Em risco valiosos'
  if r.r_score<=2:return 'Hibernando'
  return 'Regulares'
 out['segmento']=out.apply(seg,axis=1)
 return ref,out
if __name__=='__main__':
 df=load(); ref,out=rfm(df)
 con=sqlite3.connect(':memory:'); df.to_sql('pedidos',con,index=False)
 sql=(ROOT/'sql/01_rfm.sql').read_text(); check=pd.read_sql(sql,con)
 assert len(check)==len(out)
 assert abs(check.monetario.sum()-out.monetario.sum())<0.01
 assert int(check.frequencia.sum())==int(out.frequencia.sum())==df.order_id.nunique()
 summary=out.groupby('segmento').agg(clientes=('customer_unique_id','count'),pedidos=('frequencia','sum'),receita=('monetario','sum'),ticket_cliente=('monetario','mean'),recencia_media=('recencia_dias','mean')).reset_index().sort_values('receita',ascending=False)
 summary['pct_clientes']=summary.clientes/len(out)*100; summary['pct_receita']=summary.receita/out.monetario.sum()*100
 out.to_csv(ROOT/'results/rfm_clientes.csv',index=False); summary.to_csv(ROOT/'results/resumo_segmentos.csv',index=False)
 print('referencia',ref.date(),'pedidos',len(df),'clientes',len(out),'receita',round(out.monetario.sum(),2),'recompra',int((out.frequencia>1).sum()),round((out.frequencia>1).mean()*100,2))
 print(summary.round(2).to_string(index=False))
 import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
 fig,ax=plt.subplots(1,2,figsize=(12,5))
 summary.plot.barh(x='segmento',y='clientes',ax=ax[0],legend=False,title='Clientes por segmento'); ax[0].invert_yaxis()
 summary.plot.barh(x='segmento',y='pct_receita',ax=ax[1],legend=False,title='% receita por segmento'); ax[1].invert_yaxis()
 plt.tight_layout(); plt.savefig(ROOT/'results/segmentos.png',dpi=160)
