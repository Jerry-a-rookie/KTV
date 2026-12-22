pass
import os
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1')
import argparse, hashlib, json, random, sys, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('RUL_DATA',str(ROOT/'data'))).resolve()
sys.path.insert(0,str(ROOT/'vendor'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def save_atomic(obj,p):
    tmp=p.with_suffix('.tmp');torch.save(obj,tmp);os.replace(tmp,p)

OUT=Path(os.environ.get('RUL_OUTPUT',str(ROOT/'results'/'chronos_siglip_offline'))).resolve()
WEIGHTS=Path(os.environ.get('CHRONOS_DIR',str(ROOT/'pretrained'/'chronos-t5-tiny'))).resolve()
VISION=Path(os.environ.get('SIGLIP_DIR',str(ROOT/'pretrained'/'siglip2-vision'))).resolve()
SETS={**{f'{d}-{i}':('cmapss',f'{d}*0.3, {r}, 0.8*') for d in ('FD002','FD004') for i,r in enumerate(('0.03','0.08','0.3','0.6'),1)},
      **{f'OP-A-{i}':('bearings',f'OP_A*{r}, 1.0*') for i,r in enumerate(('0.05','0.1'),1)},
      **{f'OP-{d}-{i}':('bearings',f'OP_{d}*0.1, {r}*') for d in ('B','C') for i,r in enumerate(('0.1','0.5','1.0'),1)}}
MODES=['temporal','visual','concat','cross']

def source(ds):
    group, pattern=SETS[ds]; found=list((DATA/group).glob(pattern))
    if len(found)!=1: raise ValueError(f'Expected one source for {ds}: {found}')
    return found[0]

def wave(x):

    t,c=x.shape; im=Image.new('RGB',(224,224),'white'); draw=ImageDraw.Draw(im)
    for j in range(c):
        v=np.asarray(x[:,j],dtype=np.float64); v=(v-v.mean())/max(v.std(),1e-8); v=np.clip(v,-3,3)
        low=j*224/c; height=224/c; xs=np.linspace(0,223,t); ys=low+height*(.5-.44*v/3)
        draw.line(list(zip(xs.tolist(),ys.tolist())), fill=(20,40,100),width=1)
    return im

def cache(ds,part,kind):
    p=source(ds); src=p/(part+'_data.npy'); x=np.load(src,mmap_mode='r'); n,t,c=x.shape
    folder=OUT/'cache'/ds; folder.mkdir(parents=True,exist_ok=True); target=folder/(part+'_'+kind+'.npy'); manifest=folder/(part+'_'+kind+'.json'); progress=folder/(part+'_'+kind+'.progress')
    weight=(VISION if kind=='visual' else WEIGHTS)/'model.safetensors'
    sig={'version':3,'source_sha256':sha(src),'weight_sha256':sha(weight),'shape':[n,768] if kind=='visual' else [n,c,16,256], 'dtype':'float16','kind':kind,'wave':'RGB 224, per-channel current-window zscore clip3, PIL line' if kind=='visual' else None,'temporal':'16 contiguous mean bins per channel after encoder; 512 chunks for bearing' if kind=='temporal' else None,'vision_config_sha256':sha(VISION/'config.json') if kind=='visual' else None,'vision_processor_sha256':sha(VISION/'preprocessor_config.json') if kind=='visual' else None}
    if manifest.exists():
        if json.loads(manifest.read_text())!=sig: raise RuntimeError(f'Cache provenance mismatch: {manifest}')
        a=np.load(target,mmap_mode='r'); assert list(a.shape)==sig['shape']; return target
    partial=folder/(part+'_'+kind+'.partial.npy'); partial_manifest=folder/(part+'_'+kind+'.partial.json')
    if partial.exists() and partial_manifest.exists() and progress.exists() and json.loads(partial_manifest.read_text())==sig:
        start=int(progress.read_text()); arr=np.lib.format.open_memmap(partial,mode='r+')
    else:
        start=0; arr=np.lib.format.open_memmap(partial,mode='w+',dtype=np.float16,shape=tuple(sig['shape']));partial_manifest.write_text(json.dumps(sig)); progress.write_text('0')
    if kind=='visual':
        from transformers import AutoImageProcessor,SiglipVisionModel
        processor=AutoImageProcessor.from_pretrained(str(VISION),local_files_only=True,use_fast=False)
        model=SiglipVisionModel.from_pretrained(str(VISION),local_files_only=True).cuda().eval();batch=32
    else:

        from chronos import BaseChronosPipeline
        model=BaseChronosPipeline.from_pretrained(str(WEIGHTS),device_map='cuda:0',local_files_only=True);model.inner_model.eval();batch=4 if t==1024 else 12
    begin=time.time()
    for i in range(start,n,batch):
        a=np.asarray(x[i:i+batch],dtype=np.float32); assert np.isfinite(a).all()
        with torch.inference_mode():
            if kind=='visual':
                images=[wave(v) for v in a]; pixels=processor(images=images,return_tensors='pt')['pixel_values'].cuda(); z=model(pixel_values=pixels).pooler_output.cpu().numpy()
            else:
                chunk=512 if t==1024 else t; v=torch.from_numpy(a).transpose(1,2).contiguous().reshape(-1,chunk); z,_=model.embed(v); z=z[:,:chunk].reshape(len(a),c,t,256); z=torch.stack([q.mean(2) for q in torch.tensor_split(z,16,dim=2)],dim=2).numpy()
        assert np.isfinite(z).all(); arr[i:i+len(a)]=z.astype(np.float16); arr.flush(); progress.write_text(str(i+len(a)))
        if i==start or i//batch%100==0: print('CACHE',ds,part,kind,i+len(a),'/',n,flush=True)
    del arr,model;torch.cuda.empty_cache();os.replace(partial,target);manifest.write_text(json.dumps(sig),encoding='utf8');partial_manifest.unlink(missing_ok=True);progress.unlink(missing_ok=True)
    (folder/(part+'_'+kind+'_seconds.txt')).write_text(str(time.time()-begin));return target

class Samples(Dataset):
    def __init__(self,p,part,z,v):
        self.y=np.load(p/(part+'_labels.npy'),mmap_mode='r').reshape(-1);self.z=np.load(z,mmap_mode='r') if z else None;self.v=np.load(v,mmap_mode='r') if v else None
        assert all(a is None or len(a)==len(self.y) for a in [self.z,self.v])
    def __len__(self):return len(self.y)
    def __getitem__(self,i):
        z=torch.from_numpy(np.array(self.z[i],dtype=np.float32)) if self.z is not None else torch.empty(0);v=torch.from_numpy(np.array(self.v[i],dtype=np.float32)) if self.v is not None else torch.empty(0)
        return z,v,torch.tensor(float(self.y[i]),dtype=torch.float32)

class Net(nn.Module):
    def __init__(self,mode,c):
        super().__init__();self.mode=mode
        if mode!='visual': self.tproj=nn.Linear(256,128);self.channel=nn.Parameter(torch.zeros(1,c,1,128));self.position=nn.Parameter(torch.zeros(1,1,16,128));self.tnorm=nn.LayerNorm(128)
        if mode!='temporal':self.vproj=nn.Sequential(nn.Linear(768,128),nn.LayerNorm(128))
        if mode=='cross':self.cross=nn.MultiheadAttention(128,4,batch_first=True);self.norm=nn.LayerNorm(128)
        self.head=nn.Sequential(nn.Linear(256 if mode in ('concat','cross') else 128,128),nn.GELU(),nn.Linear(128,1))
    def forward(self,z,v):
        if self.mode!='visual':
            tokens=self.tnorm(self.tproj(z)+self.channel+self.position).flatten(1,2);temporal=tokens.mean(1)
        if self.mode!='temporal': visual=self.vproj(v)
        if self.mode=='temporal': h=temporal
        elif self.mode=='visual': h=visual
        elif self.mode=='concat': h=torch.cat((temporal,visual),-1)
        else: h=torch.cat((temporal,self.norm(visual+self.cross(visual[:,None,:],tokens,tokens,need_weights=False)[0][:,0])),dim=-1)
        return self.head(h).squeeze(-1)

def run(args):
    torch.set_num_threads(4);random.seed(args.seed);np.random.seed(args.seed);torch.manual_seed(args.seed);torch.cuda.manual_seed_all(args.seed)
    p=source(args.dataset);out=OUT/args.dataset/args.mode;out.mkdir(parents=True,exist_ok=True)
    needt=args.mode!='visual';needv=args.mode!='temporal'
    z={s:cache(args.dataset,s,'temporal') for s in ('train','test')} if needt else {};v={s:cache(args.dataset,s,'visual') for s in ('train','test')} if needv else {}
    train=Samples(p,'train',z.get('train'),v.get('train'));test=Samples(p,'test',z.get('test'),v.get('test'));shape=np.load(p/'train_data.npy',mmap_mode='r').shape;t,c=shape[1:];micro=2 if t==1024 else 16
    cfg={'dataset':args.dataset,'mode':args.mode,'seed':args.seed,'epochs':args.epochs,'batch_size':32,'microbatch':micro,'input_shape':[t,c],'source_sha256':{k:sha(p/(k+'.npy')) for k in ('train_data','train_labels','test_data','test_labels')},'chronos_sha256':sha(WEIGHTS/'model.safetensors') if needt else None,'siglip_sha256':sha(VISION/'model.safetensors') if needv else None,'code_sha256':sha(Path(__file__)),'selection':'final epoch','temporal_bins':16,'optimizer':'AdamW lr=.001 weight_decay=.01; ExponentialLR .99'}
    if (out/'summary.json').exists():
        if json.loads((out/'summary.json').read_text())['config']!=cfg:raise ValueError('Completed result config differs')
        print('ALREADY_DONE',args.dataset,args.mode,flush=True);return
    model=Net(args.mode,c).cuda();opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01);sch=torch.optim.lr_scheduler.ExponentialLR(opt,gamma=.99);ck=out/'latest.pt';start=1;history=[]
    if ck.exists():
        s=torch.load(ck,map_location='cuda',weights_only=False)
        if s['config']!=cfg:raise ValueError('checkpoint config differs')
        model.load_state_dict(s['model']);opt.load_state_dict(s['optimizer']);sch.load_state_dict(s['scheduler']);start=s['epoch']+1;history=s['history'];torch.set_rng_state(s['torch_rng'].cpu());torch.cuda.set_rng_state_all([x.cpu() for x in s['cuda_rng']]);random.setstate(s['python_rng']);np.random.set_state(s['numpy_rng'])
    loader=DataLoader(train,batch_size=32,shuffle=True,num_workers=0);torch.cuda.reset_peak_memory_stats();begin=time.time()
    for ep in range(start,args.epochs+1):
        model.train();total=0
        for z,v,y in loader:
            opt.zero_grad(set_to_none=True); count=len(y)
            for i in range(0,count,micro):
                zz=z[i:i+micro].cuda();vv=v[i:i+micro].cuda();yy=y[i:i+micro].cuda();pred=model(zz,vv);loss=F.mse_loss(pred,yy)
                if not torch.isfinite(loss):raise ValueError('Non-finite training loss')
                (loss*len(yy)/count).backward();total+=loss.item()*len(yy)
            opt.step()
        sch.step();history.append({'epoch':ep,'train_mse':total/len(train),'lr':opt.param_groups[0]['lr']});save_atomic({'config':cfg,'epoch':ep,'model':model.state_dict(),'optimizer':opt.state_dict(),'scheduler':sch.state_dict(),'history':history,'torch_rng':torch.get_rng_state(),'cuda_rng':torch.cuda.get_rng_state_all(),'python_rng':random.getstate(),'numpy_rng':np.random.get_state()},ck)
        if ep==1 or ep%10==0:print('EPOCH',args.dataset,args.mode,ep,history[-1]['train_mse'],flush=True)
    model.eval();pred=[]
    with torch.inference_mode():
        for z,v,y in DataLoader(test,batch_size=micro,shuffle=False,num_workers=0):pred.append(model(z.cuda(),v.cuda()).cpu().numpy())
    pred=np.concatenate(pred).astype('float64');truth=np.asarray(test.y,dtype='float64');assert pred.shape==truth.shape and np.isfinite(pred).all() and np.isfinite(truth).all();d=pred-truth;nz=truth!=0;den=np.abs(truth)+np.abs(pred)+1e-8
    metrics={'rmse':float(np.sqrt(np.mean(d*d))),'mae':float(np.mean(abs(d))),'mape_nonzero_percent':float(100*np.mean(abs(d[nz]/truth[nz]))) if nz.any() else None,'mape_zero_count':int((~nz).sum()),'smape_code_percent':float(100*np.mean(abs(d)/den)),'smape_formula_percent':float(200*np.mean(abs(d)/den))}
    np.savez_compressed(out/'predictions.npz',prediction=pred,target=truth);(out/'summary.json').write_text(json.dumps({'config':cfg,'metrics':metrics,'train_n':len(train),'test_n':len(test),'trainable_parameters':sum(x.numel() for x in model.parameters()),'peak_allocated_mib':torch.cuda.max_memory_allocated()/2**20,'elapsed_seconds_this_invocation':time.time()-begin,'history':history},indent=2),encoding='utf8');print('DONE',args.dataset,args.mode,json.dumps(metrics),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',choices=SETS,required=True);p.add_argument('--mode',choices=MODES,required=True);p.add_argument('--epochs',type=int,default=100);p.add_argument('--seed',type=int,default=20251);run(p.parse_args())
