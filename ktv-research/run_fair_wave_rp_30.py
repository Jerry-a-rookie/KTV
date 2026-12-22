pass
import os
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1')
import argparse, hashlib, json, random, shutil, time
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from torch import nn
from torch.nn import functional as F
from torch.utils.data import Dataset, DataLoader
import run_knowledge_dualview as old

base=old.base
ROOT=Path(__file__).resolve().parent
OUT=Path(os.environ.get('RUL_MULTIIMAGE_OUTPUT',str(ROOT/'results'/'multiimage_knowledge_v1'))).resolve()
VIEWS=('wave','heatmap','stft','gaf','rp')
VIEW_CONFIGS={**{v:(v,) for v in VIEWS},'all':VIEWS,
              'wave_heatmap':('wave','heatmap'),'wave_stft':('wave','stft'),
              'wave_gaf':('wave','gaf'),'wave_rp':('wave','rp'),
              'heatmap_stft':('heatmap','stft')}


def scaled(x):
    x=np.asarray(x,dtype=np.float32)
    if not np.isfinite(x).all(): raise ValueError('Nonfinite signal')
    return np.clip((x-x.mean(axis=0,keepdims=True))/np.maximum(x.std(axis=0,keepdims=True),1e-8),-3,3)


def panel_image(x,view):
    pass
    if view=='wave': return base.wave(x)
    z=scaled(x);t,c=z.shape
    if view=='heatmap':
        p=np.rint((z.T+3)*(255/6)).astype(np.uint8)
        return Image.fromarray(p,'L').resize((224,224),Image.Resampling.NEAREST).convert('RGB')
    if view not in ('stft','gaf','rp'): raise ValueError('Unknown view')
    image=Image.new('L',(224,224),0)
    for j in range(c):
        v=z[:,j]
        if view=='stft':

            n=min(128,2**int(np.floor(np.log2(t))));hop=max(1,n//4)
            frames=np.stack([v[k:k+n] for k in range(0,t-n+1,hop)])
            a=np.log1p(np.abs(np.fft.rfft(frames*np.hanning(n),axis=1))**2).T[::-1]
            lo=float(a.min());hi=float(a.max());pixels=np.rint(255*(a-lo)/max(hi-lo,1e-8)).astype(np.uint8)
        else:

            a=np.interp(np.linspace(0,t-1,64),np.arange(t),v).astype(np.float32)
            if view=='gaf':
                a=np.clip(a/3,-1,1);s=np.sqrt(np.maximum(0,1-a*a));matrix=np.outer(a,a)-np.outer(s,s)
                pixels=np.rint((matrix+1)*127.5).clip(0,255).astype(np.uint8)
            else:

                distance=np.abs(a[:,None]-a[None,:]);pixels=np.rint(255*(1-np.clip(distance/6,0,1))).astype(np.uint8)
        y0=round(j*224/c);y1=round((j+1)*224/c)
        image.paste(Image.fromarray(pixels,'L').resize((224,y1-y0),Image.Resampling.BILINEAR),(0,y0))
    return image.convert('RGB')


def cache_view(ds,part,view):
    src=base.source(ds)/(part+'_data.npy'); x=np.load(src,mmap_mode='r');n,t,c=x.shape
    folder=OUT/'cache'/ds;folder.mkdir(parents=True,exist_ok=True)
    path=folder/f'{part}_{view}.npy';meta=folder/f'{part}_{view}.json';partial=folder/f'{part}_{view}.partial.npy';pmeta=folder/f'{part}_{view}.partial.json';prog=folder/f'{part}_{view}.progress'
    sig={'version':1,'view':view,'shape':[n,49,768],'dtype':'float16','source_sha256':base.sha(src),
         'vision_sha256':base.sha(base.VISION/'model.safetensors'),'vision_config_sha256':base.sha(base.VISION/'config.json'),
         'processor_sha256':base.sha(base.VISION/'preprocessor_config.json'),'code_sha256':base.sha(Path(__file__)),
         'wave_source_sha256':base.sha(Path(base.__file__)),'patch_pool':'14x14 to 7x7 mean','window_shape':[t,c]}
    if meta.exists():
        if json.loads(meta.read_text())!=sig or list(np.load(path,mmap_mode='r').shape)!=sig['shape']: raise ValueError('Cache mismatch')
        return path
    if all(p.exists() for p in (partial,pmeta,prog)) and json.loads(pmeta.read_text())==sig:
        start=int(prog.read_text());buf=np.lib.format.open_memmap(partial,mode='r+')
    else:
        if any(p.exists() for p in (partial,pmeta,prog)):raise ValueError('Invalid partial cache')
        start=0;buf=np.lib.format.open_memmap(partial,mode='w+',dtype=np.float16,shape=tuple(sig['shape']));pmeta.write_text(json.dumps(sig));prog.write_text('0')
    from transformers import AutoImageProcessor,SiglipVisionModel
    processor=AutoImageProcessor.from_pretrained(str(base.VISION),local_files_only=True,use_fast=False)
    model=SiglipVisionModel.from_pretrained(str(base.VISION),local_files_only=True).cuda().eval();model.requires_grad_(False)
    starttime=time.time();batch=16
    for i in range(start,n,batch):
        data=np.asarray(x[i:i+batch],dtype=np.float32)
        images=[panel_image(a,view) for a in data];pixels=processor(images=images,return_tensors='pt')['pixel_values'].cuda()
        with torch.inference_mode():
            h=model(pixel_values=pixels).last_hidden_state
            if h.shape[1:]!=(196,768):raise ValueError('Unexpected patch shape')
            h=F.avg_pool2d(h.reshape(len(data),14,14,768).permute(0,3,1,2),2).permute(0,2,3,1).reshape(len(data),49,768)
        vals=h.cpu().numpy()
        if not np.isfinite(vals).all():raise ValueError('Nonfinite feature')
        buf[i:i+len(data)]=vals.astype(np.float16);buf.flush();prog.write_text(str(i+len(data)))
        if i==start or i//batch%100==0:print('CACHE',ds,part,view,i+len(data),'/',n,flush=True)
    del buf,model;torch.cuda.empty_cache();os.replace(partial,path);meta.write_text(json.dumps(sig,indent=2));pmeta.unlink();prog.unlink()
    (folder/f'{part}_{view}_seconds.txt').write_text(str(time.time()-starttime))
    return path


class Samples(Dataset):
    def __init__(self,p,part,views,temporal):
        self.y=np.load(p/(part+'_labels.npy'),mmap_mode='r').reshape(-1)
        self.views=[np.load(v,mmap_mode='r') for v in views];self.t=np.load(temporal,mmap_mode='r') if temporal else None
        if any(len(x)!=len(self.y) for x in self.views) or (self.t is not None and len(self.t)!=len(self.y)):raise ValueError('Count mismatch')
    def __len__(self):return len(self.y)
    def __getitem__(self,i):
        v=torch.from_numpy(np.stack([x[i] for x in self.views]).astype(np.float32));t=torch.from_numpy(np.array(self.t[i],dtype=np.float32)) if self.t is not None else torch.empty(0)
        return t,v,torch.tensor(float(self.y[i]))


class Net(nn.Module):
    def __init__(self,c,nviews,with_time,knowledge):
        super().__init__();self.with_time=with_time
        if with_time:
            self.tp=nn.Linear(256,128);self.cn=nn.Parameter(torch.zeros(1,c,1,128));self.pos_t=nn.Parameter(torch.zeros(1,1,16,128));self.tnorm=nn.LayerNorm(128)
        self.vp=nn.Linear(768,128);self.vn=nn.LayerNorm(128);self.view=nn.Parameter(torch.zeros(1,nviews,1,128));self.pos_v=nn.Parameter(torch.zeros(1,1,49,128))
        self.mixer=nn.TransformerEncoderLayer(128,4,256,dropout=0,activation='gelu',batch_first=True,norm_first=True)
        self.register_buffer('knowledge',knowledge.clone());self.qp=nn.Linear(1024,128);self.qn=nn.LayerNorm(128)
        self.modality=nn.Parameter(torch.zeros(1,2,128));self.attn=nn.MultiheadAttention(128,4,dropout=0,batch_first=True);self.kn=nn.LayerNorm(128)
        self.head=nn.Sequential(nn.Linear(384 if with_time else 256,128),nn.GELU(),nn.Linear(128,1))
    def forward(self,t,v,attention=False):
        if not torch.isfinite(v).all() or (self.with_time and not torch.isfinite(t).all()):raise ValueError('Nonfinite input')
        image=self.mixer(self.vn(self.vp(v)+self.view+self.pos_v).flatten(1,2));parts=[]
        if self.with_time:
            ts=self.tnorm(self.tp(t)+self.cn+self.pos_t).flatten(1,2);parts.append(ts.mean(1));kv=torch.cat((ts+self.modality[:,0:1],image+self.modality[:,1:2]),1);n=ts.shape[1]
        else:kv=image+self.modality[:,1:2];n=0
        parts.append(image.mean(1));q=self.qn(self.qp(self.knowledge))[None].expand(len(v),-1,-1)
        k,w=self.attn(q,kv,kv,need_weights=attention,average_attn_weights=False);parts.append(self.kn(k).mean(1));y=self.head(torch.cat(parts,-1)).squeeze(-1)
        return (y,w,n) if attention else y


def train(a):
    if not torch.cuda.is_available():raise RuntimeError('CUDA required')
    torch.set_num_threads(4);random.seed(a.seed);np.random.seed(a.seed);torch.manual_seed(a.seed);torch.cuda.manual_seed_all(a.seed)
    views=VIEW_CONFIGS[a.view];p=base.source(a.dataset);_,t,c=np.load(p/'train_data.npy',mmap_mode='r').shape
    if (t,c) not in ((30,14),(1024,2)):raise ValueError('Unexpected data shape')
    torch.cuda.reset_peak_memory_stats();feature_began=time.perf_counter()
    patch={s:[cache_view(a.dataset,s,v) for v in views] for s in ('train','test')}
    temporal={}
    if a.chronos:
        old.OUT=OUT;old.base.OUT=OUT
        temporal={s:old.dual._original_cache(a.dataset,s,'temporal') for s in ('train','test')}
    torch.cuda.synchronize();feature_seconds=time.perf_counter()-feature_began;feature_peak_mib=torch.cuda.max_memory_allocated()/2**20
    q,kmeta=old.load_knowledge(a.dataset,'knowledge_query');trainset=Samples(p,'train',patch['train'],temporal.get('train'))
    micro=a.microbatch
    config={'dataset':a.dataset,'view':a.view,'chronos':a.chronos,'epochs':a.epochs,'seed':a.seed,'microbatch':micro,'batch':32,
            'script_sha256':base.sha(Path(__file__)),'source_sha256':{k:base.sha(p/(k+'.npy')) for k in ('train_data','train_labels','test_data','test_labels')},
            'patch_manifest_sha256':{s:[base.sha(OUT/'cache'/a.dataset/f'{s}_{v}.json') for v in views] for s in ('train','test')},
            'temporal_manifest_sha256':{s:base.sha(OUT/'cache'/a.dataset/f'{s}_temporal.json') for s in temporal},'knowledge':kmeta,
            'optimizer':'AdamW lr=.001 weight_decay=.01 exponential gamma=.99','selection':'final epoch','input_shape':[t,c]}
    out=OUT/'runs'/a.dataset/('multiimage_'+a.view)/('chronos' if a.chronos else 'image_only')/f'seed_{a.seed}';out.mkdir(parents=True,exist_ok=True)
    (out/'checkpoints').mkdir(exist_ok=True)
    summary=out/'summary.json';ck=out/'latest.pt'
    if summary.exists():
        if json.loads(summary.read_text())['config']!=config:raise ValueError('Existing result mismatch')
        print('ALREADY_DONE',a.dataset,a.view,a.chronos,flush=True);return

    random.seed(a.seed);np.random.seed(a.seed);torch.manual_seed(a.seed);torch.cuda.manual_seed_all(a.seed)
    net=Net(c,len(views),a.chronos,q).cuda();opt=torch.optim.AdamW(net.parameters(),lr=.001,weight_decay=.01);scheduler=torch.optim.lr_scheduler.ExponentialLR(opt,gamma=.99);start=1;history=[]
    if ck.exists():
        s=torch.load(ck,map_location='cuda',weights_only=False)
        if s['config']!=config:raise ValueError('Checkpoint mismatch')
        net.load_state_dict(s['model']);opt.load_state_dict(s['optimizer']);scheduler.load_state_dict(s['scheduler']);start=s['epoch']+1;history=s['history'];torch.set_rng_state(s['torch_rng'].cpu());torch.cuda.set_rng_state_all([v.cpu() for v in s['cuda_rng']]);random.setstate(s['python_rng']);np.random.set_state(s['numpy_rng'])
    loader=DataLoader(trainset,batch_size=32,shuffle=True,num_workers=0);torch.cuda.reset_peak_memory_stats();began=time.perf_counter()
    for epoch in range(start,a.epochs+1):
        net.train();total=0
        for ts,v,y in loader:
            opt.zero_grad(set_to_none=True);count=len(y)
            for i in range(0,count,micro):
                target=y[i:i+micro].cuda();loss=F.mse_loss(net(ts[i:i+micro].cuda(),v[i:i+micro].cuda()),target)
                if not torch.isfinite(loss):raise ValueError('Nonfinite loss')
                (loss*len(target)/count).backward();total+=loss.item()*len(target)
            opt.step()
        scheduler.step();history.append({'epoch':epoch,'train_mse':total/len(trainset),'lr':opt.param_groups[0]['lr']})
        base.save_atomic({'config':config,'epoch':epoch,'model':net.state_dict(),'optimizer':opt.state_dict(),'scheduler':scheduler.state_dict(),'history':history,'torch_rng':torch.get_rng_state(),'cuda_rng':torch.cuda.get_rng_state_all(),'python_rng':random.getstate(),'numpy_rng':np.random.get_state()},ck)
        base.save_atomic({'config':config,'epoch':epoch,'model':net.state_dict()},out/'checkpoints'/f'epoch_{epoch:03}.pt')
        if epoch==1 or epoch%10==0:print('EPOCH',a.dataset,a.view,a.chronos,epoch,history[-1]['train_mse'],flush=True)
    torch.cuda.synchronize();train_seconds=time.perf_counter()-began
    testset=Samples(p,'test',patch['test'],temporal.get('test'));net.eval();pred=[];att=[];test_began=time.perf_counter()
    with torch.inference_mode():
        for ts,v,_ in DataLoader(testset,batch_size=micro,shuffle=False,num_workers=0):
            y,w,n=net(ts.cuda(),v.cuda(),attention=True);pred.append(y.cpu().numpy())
            groups=([w[:,:,:,:n].sum(-1)] if n else [])+[w[:,:,:,n+j*49:n+(j+1)*49].sum(-1) for j in range(len(views))]
            att.append(torch.stack(groups,-1).cpu().numpy())
    torch.cuda.synchronize();test_seconds=time.perf_counter()-test_began
    pred=np.concatenate(pred).astype('float64');truth=np.asarray(testset.y,dtype='float64')
    if pred.shape!=truth.shape or not np.isfinite(pred).all() or not np.isfinite(truth).all():raise ValueError('Invalid prediction')
    d=pred-truth;nz=truth!=0;den=np.abs(truth)+np.abs(pred)+1e-8
    metrics={'rmse':float(np.sqrt(np.mean(d*d))),'mae':float(np.mean(abs(d))),'mape_nonzero_percent':float(100*np.mean(abs(d[nz]/truth[nz]))) if nz.any() else None,'mape_zero_count':int((~nz).sum()),'min_nonzero_target':float(np.min(abs(truth[nz]))) if nz.any() else None,'smape_code_percent':float(100*np.mean(abs(d)/den)),'smape_formula_percent':float(200*np.mean(abs(d)/den))}
    np.savez_compressed(out/'predictions.npz',prediction=pred,target=truth);np.save(out/'attention_groups.npy',np.concatenate(att).astype(np.float32))
    shutil.copy2(out/'checkpoints'/f'epoch_{a.epochs:03}.pt',out/f'epoch_{a.epochs}.pt')
    (out/'training_curve.csv').write_text('epoch,train_mse,lr\n'+''.join(f"{r['epoch']},{r['train_mse']},{r['lr']}\n" for r in history),encoding='utf-8')
    summary.write_text(json.dumps({'config':config,'metrics':metrics,'train_n':len(trainset),'test_n':len(testset),'trainable_parameters':sum(p.numel() for p in net.parameters() if p.requires_grad),'peak_allocated_mib_train_and_test':torch.cuda.max_memory_allocated()/2**20,'feature_cache_peak_allocated_mib_this_invocation':feature_peak_mib,'feature_cache_seconds_this_invocation':feature_seconds,'training_seconds_this_invocation':train_seconds,'test_seconds_including_attention':test_seconds,'timing_note':'Training time excludes frozen feature extraction/cache; includes checkpoint writes; resume timing is for this invocation only. Cache hit time is not the original extraction cost. Test excludes offline feature extraction and includes attention logging.','history':history,'attention_note':'Image slots have mixed through self-attention; group weights are not isolated source attribution.'},indent=2))
    print('DONE',a.dataset,a.view,a.chronos,json.dumps(metrics),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',choices=base.SETS,required=True);p.add_argument('--view',choices=tuple(VIEW_CONFIGS),required=True);p.add_argument('--chronos',action='store_true');p.add_argument('--epochs',type=int,default=100);p.add_argument('--seed',type=int,default=2026);p.add_argument('--microbatch',type=int,default=32);train(p.parse_args())
