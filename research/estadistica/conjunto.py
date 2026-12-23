import numpy as np,pandas as pd,zipfile,io,pathlib
P=pathlib.Path(__file__).parent
def read(k,s,arm):

 paths=[p for p in (P.parent/"evidencias"/{4: 'efficientnet_seed44', 5: 'efficientnet_seed43', 6: 'mobilenet_fine_tuning', 7: 'efficientnet_seed42', 8: 'notebook19', 9: 'notebook20', 10: 'particiones', 11: 'auditoria'}[k]).rglob("predicciones_validacion.csv") if p.as_posix().endswith(f"seed_{s}_{arm}/predicciones_validacion.csv")]; assert len(paths)==1,paths
 return pd.read_csv(paths[0])
keys=['Ruta','Categoria','Etiqueta','Grupo','SHA256']; minor=['IC','Smoke Detector','Blood Pressure Monitor','Photovoltaic Panel','Cable','Flashdrive','Digital Oscilloscope']; arrays=[]; ref=None
for ks in [[7,5,4],[6,6,6]]:
 for arm in ['fine_tuning','frozen_continuation']:
  for k,s in zip(ks,[42,43,44]):
   d=read(k,s,arm).sort_values('Ruta').reset_index(drop=True)
   if ref is None: ref=d[keys]; groups,inv=np.unique(d.Grupo,return_inverse=True); mi=np.unique(d.Etiqueta[d.Categoria.isin(minor)])
   assert ref.equals(d[keys]); m=np.zeros((len(groups),23,23),dtype=np.int16);np.add.at(m,(inv,d.Etiqueta,d.Etiqueta_Predicha),1); arrays.append(m.reshape(len(groups),-1))
A=np.stack(arrays,axis=2).reshape(len(groups),-1).astype(float)
def metrics(x):
 m=x.reshape(-1,23,23,12).transpose(0,3,1,2);tp=np.diagonal(m,axis1=2,axis2=3);r=np.divide(tp,m.sum(3),out=np.zeros_like(tp),where=m.sum(3)>0);p=np.divide(tp,m.sum(2),out=np.zeros_like(tp),where=m.sum(2)>0);f=np.divide(2*p*r,p+r,out=np.zeros_like(p),where=p+r>0);return np.stack([tp.sum(2)/m.sum((2,3)),p.mean(2),r.mean(2),f.mean(2),r[:,:,mi].mean(2),f[:,:,mi].mean(2)],axis=-1).reshape(-1,4,3,6).mean(2)*100
rng=np.random.default_rng(2027); n=len(groups);point=metrics(A.sum(0)[None,:])[0]; boot=np.concatenate([metrics(rng.multinomial(n,np.full(n,1/n),size=50)@A) for _ in range(40)])
rows=[]
for name,a,b in [('EfficientNet FT - congelado',0,1),('MobileNet FT - congelado',2,3),('EfficientNet FT - MobileNet FT',0,2)]:
 for j,metric in enumerate(['Accuracy','Precision macro','Recall macro','F1 macro','Recall minoritario','F1 minoritario']):
  lo,hi=np.percentile(boot[:,a,j]-boot[:,b,j],[2.5,97.5]);rows.append([name,metric,point[a,j]-point[b,j],lo,hi,n,2000])
pd.DataFrame(rows,columns=['Contraste','Metrica','Diferencia_pp','IC95_inf','IC95_sup','Grupos','Replicas']).to_csv(P/'bootstrap_conjunto.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
