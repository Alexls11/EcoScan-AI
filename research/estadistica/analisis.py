import zipfile, pathlib, io, numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix
P=pathlib.Path(__file__).parent
BASE=P.parent
def read(k,s):

 paths=[p for p in (BASE/"evidencias"/{4: 'efficientnet_seed44', 5: 'efficientnet_seed43', 6: 'mobilenet_fine_tuning', 7: 'efficientnet_seed42', 8: 'notebook19', 9: 'notebook20', 10: 'particiones', 11: 'auditoria'}[k]).rglob("*") if p.is_file() and p.as_posix().endswith(s)]; assert len(paths)==1,(k,s,paths)
 return pd.read_csv(paths[0])
minor=['IC','Smoke Detector','Blood Pressure Monitor','Photovoltaic Panel','Cable','Flashdrive','Digital Oscilloscope']
rows=[]
for k,seed in [(7,42),(5,43),(4,44)]:
 d=read(k,'comparacion_E12.csv').set_index('Unnamed: 0')
 for arm in ['E04_original','continuacion_congelada','fine_tuning']:
  rows.append(dict(Semilla=seed,Brazo=arm,**(d[arm]*100).to_dict()))
a=pd.DataFrame(rows); a.to_csv(P/'efficientnet_tres_semillas.csv',index=False)
a.groupby('Brazo').agg({c:['mean','std'] for c in a.columns[2:]}).to_csv(P/'resumen_semillas.csv')
print(a.pivot(index='Semilla',columns='Brazo',values='F1_Macro')); print(a.groupby('Brazo').F1_Macro.agg(['mean','std']))
def paired(k,s1,s2,tag):
 x,y=read(k,s1),read(k,s2); keys=['Ruta','Categoria','Etiqueta','Grupo','SHA256']; assert x[keys].equals(y[keys]); labels=x.Etiqueta.to_numpy(); mi=np.unique(labels[x.Categoria.isin(minor)]); assert len(mi)==7
 groups,inv=np.unique(x.Grupo,return_inverse=True); n=len(groups); arr=[]
 for d in [x,y]:
  m=np.zeros((n,23,23),dtype=np.int16); np.add.at(m,(inv,labels,d.Etiqueta_Predicha.to_numpy()),1); arr.append(m.reshape(n,-1))
 def metrics(m):
  m=m.reshape(-1,23,23); tp=np.diagonal(m,axis1=1,axis2=2); r=np.divide(tp,m.sum(2),out=np.zeros_like(tp,dtype=float),where=m.sum(2)>0); p=np.divide(tp,m.sum(1),out=np.zeros_like(tp,dtype=float),where=m.sum(1)>0); f=np.divide(2*p*r,p+r,out=np.zeros_like(p),where=p+r>0); return np.stack([tp.sum(1)/m.sum((1,2)),p.mean(1),r.mean(1),f.mean(1),r[:,mi].mean(1),f[:,mi].mean(1)],axis=1)*100
 rng=np.random.default_rng(2027); reps=[[],[]];
 for start in range(0,2000,50):
  w=rng.multinomial(n,np.full(n,1/n),size=50).astype(float)
  for i,m in enumerate(arr): reps[i].append(metrics(w@m))
 b,c=map(np.concatenate,reps); point=[metrics(m.sum(0)[None,:])[0] for m in arr]; out=[]
 for j,name in enumerate(['Accuracy','Precision_macro','Recall_macro','F1_macro','Recall_minoritarias','F1_minoritarias']):
  for label,pt,v in [('A',point[0][j],b[:,j]),('B',point[1][j],c[:,j]),('A-B',point[0][j]-point[1][j],b[:,j]-c[:,j])]:
   lo,hi=np.percentile(v,[2.5,97.5]); out.append([tag,name,label,pt,lo,hi,n,2000])
 return out
out=paired(9,'predicciones_E12_fine_tuning_42.csv','predicciones_E11_fine_tuning_42.csv','Test: EfficientNetB0 - MobileNetV2')
for k,s in [(7,42),(5,43),(4,44)]:
 out+=paired(k,f'seed_{s}_fine_tuning/predicciones_validacion.csv',f'seed_{s}_frozen_continuation/predicciones_validacion.csv',f'Validation: FT - congelado seed {s}')
pd.DataFrame(out,columns=['Contraste','Metrica','Serie','Estimacion_pct_o_pp','IC95_inf','IC95_sup','Grupos','Replicas']).to_csv(P/'bootstrap_ampliado.csv',index=False)
print(pd.DataFrame(out,columns=['Contraste','Metrica','Serie','Estimacion','Inferior','Superior','Grupos','Replicas']).query('Serie=="A-B"').to_string(index=False))
