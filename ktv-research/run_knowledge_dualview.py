pass
import os
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1')
import argparse
import json
import random
import shutil
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset
import run_dualview as dual

base = dual.base
ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get('RUL_KNOWLEDGE_OUTPUT', str(ROOT / 'results' / 'knowledge_dualview_v1'))).resolve()
KNOWLEDGE = Path(os.environ.get('RUL_KNOWLEDGE_DIR', str(ROOT / 'knowledge'))).resolve()
MODES = ('baseline', 'image_mix', 'random_query', 'knowledge_query')
SEED_RANDOM_QUERY = 131071


def load_knowledge(ds, mode):
    name = 'cmapss' if base.SETS[ds][0] == 'cmapss' else 'xjtu_sy'
    folder = KNOWLEDGE / name
    manifest_path = folder / 'embedding_manifest.json'
    embedding_path = folder / 'knowledge_embeddings.npy'
    verified_path = folder / 'knowledge_verified.jsonl'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    rows = [json.loads(x) for x in verified_path.read_text(encoding='utf-8').splitlines() if x.strip()]
    expected_name = 'C-MAPSS' if name == 'cmapss' else 'XJTU-SY'
    if manifest['dataset'] != expected_name or any(x['dataset'] != expected_name or x['verification_status'] != 'verified' for x in rows):
        raise ValueError('Knowledge dataset or verification status mismatch')
    if base.sha(verified_path) != manifest['input_sha256'] or base.sha(embedding_path) != manifest['embeddings_sha256']:
        raise ValueError('Knowledge file hash mismatch')
    if [x['knowledge_id'] for x in rows] != [x['knowledge_id'] for x in manifest['rows']] or [x['knowledge_text'] for x in rows] != [x['knowledge_text'] for x in manifest['rows']]:
        raise ValueError('Knowledge row identity/order mismatch')
    arr = np.load(embedding_path, allow_pickle=False)
    if arr.shape != (len(rows), 1024) or list(arr.shape) != manifest['shape'] or not np.isfinite(arr).all():
        raise ValueError('Knowledge embedding shape or finiteness mismatch')
    if mode == 'random_query':
        gen = torch.Generator(device='cpu').manual_seed(SEED_RANDOM_QUERY)
        queries = F.normalize(torch.randn(arr.shape, generator=gen), dim=-1)
    else:
        queries = torch.from_numpy(arr.copy()).float()
    return queries, {'dataset': expected_name, 'knowledge_sha256': base.sha(embedding_path),
                     'manifest_sha256': base.sha(manifest_path), 'rows_sha256': base.sha(verified_path),
                     'query_seed': SEED_RANDOM_QUERY if mode == 'random_query' else None}


def cache_patches(ds, part):
    src = base.source(ds) / (part + '_data.npy')
    data = np.load(src, mmap_mode='r'); n, t, c = data.shape
    folder = OUT / 'cache' / ds; folder.mkdir(parents=True, exist_ok=True)
    target = folder / (part + '_two_view_patches.npy')
    manifest = folder / (part + '_two_view_patches.json')
    partial = folder / (part + '_two_view_patches.partial.npy')
    meta = folder / (part + '_two_view_patches.partial.json')
    progress = folder / (part + '_two_view_patches.progress')
    sig = {'version': 1, 'source_sha256': base.sha(src), 'vision_sha256': base.sha(base.VISION/'model.safetensors'),
           'config_sha256': base.sha(base.VISION/'config.json'), 'processor_sha256': base.sha(base.VISION/'preprocessor_config.json'),
           'code_sha256': base.sha(Path(__file__)), 'base_sha256': base.sha(Path(base.__file__)),
           'dual_sha256': base.sha(Path(dual.__file__)), 'shape': [n,2,49,768], 'dtype': 'float16',
           'views': ['wave','channel_time_heatmap' if t == 30 else 'stft_128_hop32_logpower'],
           'pool': '2x2 mean of 14x14 final hidden patch grid'}
    if manifest.exists():
        if json.loads(manifest.read_text(encoding='utf-8')) != sig:
            raise ValueError('Patch cache provenance mismatch')
        a = np.load(target, mmap_mode='r');
        if list(a.shape) != sig['shape'] or a.dtype != np.float16: raise ValueError('Patch cache invalid')
        return target
    if partial.exists() and meta.exists() and progress.exists() and json.loads(meta.read_text(encoding='utf-8')) == sig:
        start = int(progress.read_text()); buf = np.lib.format.open_memmap(partial, mode='r+')
    else:
        if any(p.exists() for p in (partial,meta,progress)): raise ValueError('Partial cache inconsistent; inspect before resuming')
        start = 0; buf = np.lib.format.open_memmap(partial, mode='w+', dtype=np.float16, shape=tuple(sig['shape']))
        meta.write_text(json.dumps(sig), encoding='utf-8'); progress.write_text('0')
    from transformers import AutoImageProcessor, SiglipVisionModel
    processor = AutoImageProcessor.from_pretrained(str(base.VISION), local_files_only=True, use_fast=False)
    model = SiglipVisionModel.from_pretrained(str(base.VISION), local_files_only=True).cuda().eval()
    model.requires_grad_(False); batch = 16; started = time.time()
    for i in range(start, n, batch):
        x = np.asarray(data[i:i+batch], dtype=np.float32)
        if not np.isfinite(x).all(): raise ValueError('Non-finite window')
        views = []
        for make in (base.wave, dual.aux_image):
            pixels = processor(images=[make(a) for a in x], return_tensors='pt')['pixel_values'].cuda()
            with torch.inference_mode():
                hidden = model(pixel_values=pixels).last_hidden_state
                if hidden.shape[1:] != (196,768): raise ValueError(f'Unexpected vision patches: {hidden.shape}')
                pooled = F.avg_pool2d(hidden.reshape(len(x),14,14,768).permute(0,3,1,2), 2, 2)
                views.append(pooled.permute(0,2,3,1).reshape(len(x),49,768).cpu().numpy())
        result = np.stack(views, axis=1)
        if not np.isfinite(result).all(): raise ValueError('Non-finite vision features')
        buf[i:i+len(x)] = result.astype(np.float16); buf.flush(); progress.write_text(str(i+len(x)))
        if i == start or i//batch%100 == 0: print('PATCH_CACHE',ds,part,i+len(x),'/',n,flush=True)
    del buf, model; torch.cuda.empty_cache(); os.replace(partial,target)
    manifest.write_text(json.dumps(sig,indent=2),encoding='utf-8'); meta.unlink(); progress.unlink()
    (folder/(part+'_patch_seconds.txt')).write_text(str(time.time()-started))
    return target


class Samples(Dataset):
    def __init__(self, path, part, temporal, visual):
        self.y = np.load(path/(part+'_labels.npy'), mmap_mode='r').reshape(-1)
        self.t = np.load(temporal, mmap_mode='r'); self.v = np.load(visual, mmap_mode='r')
        if len(self.y) != len(self.t) or len(self.y) != len(self.v): raise ValueError('Sample count mismatch')
    def __len__(self): return len(self.y)
    def __getitem__(self, i):
        return (torch.from_numpy(np.array(self.t[i], dtype=np.float32)),
                torch.from_numpy(np.array(self.v[i], dtype=np.float32)), torch.tensor(float(self.y[i])))


class Net(nn.Module):
    def __init__(self, channels, mode, queries=None):
        super().__init__(); self.mode = mode
        self.tproj=nn.Linear(256,128); self.channel=nn.Parameter(torch.zeros(1,channels,1,128))
        self.time=nn.Parameter(torch.zeros(1,1,16,128)); self.tnorm=nn.LayerNorm(128)
        self.vproj=nn.Linear(768,128); self.vnorm=nn.LayerNorm(128)
        self.view=nn.Parameter(torch.zeros(1,2,1,128)); self.position=nn.Parameter(torch.zeros(1,1,49,128))
        self.image_mix=nn.TransformerEncoderLayer(d_model=128,nhead=4,dim_feedforward=256,dropout=0.0,activation='gelu',batch_first=True,norm_first=True)
        if mode in ('random_query','knowledge_query'):
            self.register_buffer('knowledge', queries.clone()); self.qproj=nn.Linear(1024,128); self.qnorm=nn.LayerNorm(128)
            self.modality=nn.Parameter(torch.zeros(1,2,128)); self.cross=nn.MultiheadAttention(128,4,dropout=0,batch_first=True)
            self.knorm=nn.LayerNorm(128)
        self.head=nn.Sequential(nn.Linear(384 if mode in ('random_query','knowledge_query') else 256,128),nn.GELU(),nn.Linear(128,1))

    def forward(self, temporal, visual, return_attention=False):
        if not torch.isfinite(temporal).all() or not torch.isfinite(visual).all(): raise ValueError('Non-finite features')
        t=self.tnorm(self.tproj(temporal)+self.channel+self.time).flatten(1,2)
        v=self.vnorm(self.vproj(visual)+self.view+self.position).flatten(1,2)
        v=self.image_mix(v); pieces=[t.mean(1),v.mean(1)]; weights=None
        if self.mode in ('random_query','knowledge_query'):
            q=self.qnorm(self.qproj(self.knowledge)).unsqueeze(0).expand(len(t),-1,-1)
            kv=torch.cat((t+self.modality[:,0:1,:],v+self.modality[:,1:2,:]),dim=1)
            out,weights=self.cross(q,kv,kv,need_weights=return_attention,average_attn_weights=False)
            pieces.append(self.knorm(out).mean(1))
        pred=self.head(torch.cat(pieces,dim=-1)).squeeze(-1)
        return (pred,weights,t.shape[1]) if return_attention else pred


def seed_all(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)


def reuse_temporal_cache(ds):
    pass
    old=ROOT/'results'/'dualview_offline'/'cache'/ds; new=OUT/'cache'/ds
    new.mkdir(parents=True,exist_ok=True)
    for part in ('train','test'):
        old_array=old/(part+'_temporal.npy'); old_meta=old/(part+'_temporal.json')
        new_array=new/old_array.name; new_meta=new/old_meta.name
        if old_array.exists() and old_meta.exists() and not new_array.exists() and not new_meta.exists():
            try: os.link(old_array,new_array)
            except OSError: shutil.copy2(old_array,new_array)
            shutil.copy2(old_meta,new_meta)


def train(args):
    if not torch.cuda.is_available(): raise RuntimeError('CUDA GPU required for this pilot')
    torch.set_num_threads(4); seed_all(args.seed)
    reuse_temporal_cache(args.dataset)
    if args.mode == 'baseline':
        dual.OUT=OUT; base.OUT=OUT; args.mode='concat'; base.run(args); return
    base.OUT=OUT
    p=base.source(args.dataset); shape=np.load(p/'train_data.npy',mmap_mode='r').shape; _,t,c=shape
    if (t,c) not in ((30,14),(1024,2)): raise ValueError('Unexpected current-window shape')

    temporal={s:dual._original_cache(args.dataset,s,'temporal') for s in ('train','test')}
    patches={s:cache_patches(args.dataset,s) for s in ('train','test')}
    queries,kmeta=load_knowledge(args.dataset,args.mode) if args.mode in ('random_query','knowledge_query') else (None,None)
    train_set=Samples(p,'train',temporal['train'],patches['train'])
    micro=2 if t==1024 else 16
    cfg={'dataset':args.dataset,'mode':args.mode,'epochs':args.epochs,'seed':args.seed,'batch_size':32,'microbatch':micro,
         'input_shape':[t,c],'source_sha256':{k:base.sha(p/(k+'.npy')) for k in ('train_data','train_labels','test_data','test_labels')},
         'chronos_sha256':base.sha(base.WEIGHTS/'model.safetensors'),'vision_sha256':base.sha(base.VISION/'model.safetensors'),
         'script_sha256':base.sha(Path(__file__)),'base_sha256':base.sha(Path(base.__file__)),'dual_sha256':base.sha(Path(dual.__file__)),
         'patch_manifest_sha256':{s:base.sha(OUT/'cache'/args.dataset/(s+'_two_view_patches.json')) for s in ('train','test')},
         'temporal_manifest_sha256':{s:base.sha(OUT/'cache'/args.dataset/(s+'_temporal.json')) for s in ('train','test')},
         'knowledge':kmeta,'optimizer':'AdamW lr=0.001 weight_decay=0.01 ExponentialLR gamma=0.99','selection':'final epoch'}
    out=OUT/args.dataset/args.mode;out.mkdir(parents=True,exist_ok=True)
    if (out/'summary.json').exists():
        if json.loads((out/'summary.json').read_text(encoding='utf-8'))['config'] != cfg: raise ValueError('Existing result configuration differs')
        print('ALREADY_DONE',args.dataset,args.mode,flush=True);return
    model=Net(c,args.mode,queries).cuda();opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01)
    sch=torch.optim.lr_scheduler.ExponentialLR(opt,gamma=.99); ck=out/'latest.pt'; start=1; history=[]
    if ck.exists():
        state=torch.load(ck,map_location='cuda',weights_only=False)
        if state['config'] != cfg: raise ValueError('Checkpoint configuration mismatch')
        model.load_state_dict(state['model']);opt.load_state_dict(state['optimizer']);sch.load_state_dict(state['scheduler'])
        start=state['epoch']+1;history=state['history'];torch.set_rng_state(state['torch_rng'].cpu())
        torch.cuda.set_rng_state_all([x.cpu() for x in state['cuda_rng']]);random.setstate(state['python_rng']);np.random.set_state(state['numpy_rng'])
    loader=DataLoader(train_set,batch_size=32,shuffle=True,num_workers=0)
    torch.cuda.reset_peak_memory_stats(); started=time.time()
    for epoch in range(start,args.epochs+1):
        model.train(); total=0.0
        for z,v,y in loader:
            opt.zero_grad(set_to_none=True); n=len(y)
            for i in range(0,n,micro):
                a=z[i:i+micro].cuda();b=v[i:i+micro].cuda();target=y[i:i+micro].cuda()
                loss=F.mse_loss(model(a,b),target)
                if not torch.isfinite(loss): raise ValueError('Non-finite training loss')
                (loss*len(target)/n).backward();total+=loss.item()*len(target)
            opt.step()
        sch.step();history.append({'epoch':epoch,'train_mse':total/len(train_set),'lr':opt.param_groups[0]['lr']})
        base.save_atomic({'config':cfg,'epoch':epoch,'model':model.state_dict(),'optimizer':opt.state_dict(),'scheduler':sch.state_dict(),
                          'history':history,'torch_rng':torch.get_rng_state(),'cuda_rng':torch.cuda.get_rng_state_all(),
                          'python_rng':random.getstate(),'numpy_rng':np.random.get_state()},ck)
        if epoch==1 or epoch%10==0: print('EPOCH',args.dataset,args.mode,epoch,history[-1]['train_mse'],flush=True)

    test_set=Samples(p,'test',temporal['test'],patches['test']);model.eval();pred=[];attention=[]
    with torch.inference_mode():
        for z,v,_ in DataLoader(test_set,batch_size=micro,shuffle=False,num_workers=0):
            value,w,nt=model(z.cuda(),v.cuda(),return_attention=True);pred.append(value.cpu().numpy())
            if w is not None:

                attention.append(torch.stack((w[:,:,:,:nt].sum(-1),w[:,:,:,nt:nt+49].sum(-1),w[:,:,:,nt+49:].sum(-1)),dim=-1).cpu().numpy())
    pred=np.concatenate(pred).astype('float64');truth=np.asarray(test_set.y,dtype='float64')
    if pred.shape!=truth.shape or not np.isfinite(pred).all() or not np.isfinite(truth).all(): raise ValueError('Incomplete or invalid predictions')
    d=pred-truth;nz=truth!=0;den=np.abs(truth)+np.abs(pred)+1e-8
    metrics={'rmse':float(np.sqrt(np.mean(d*d))),'mae':float(np.mean(abs(d))),
             'mape_nonzero_percent':float(100*np.mean(abs(d[nz]/truth[nz]))) if nz.any() else None,
             'mape_zero_count':int((~nz).sum()),'min_nonzero_target':float(np.min(abs(truth[nz]))) if nz.any() else None,
             'smape_code_percent':float(100*np.mean(abs(d)/den)),'smape_formula_percent':float(200*np.mean(abs(d)/den))}
    np.savez_compressed(out/'predictions.npz',prediction=pred,target=truth)
    if attention: np.save(out/'attention_groups.npy',np.concatenate(attention).astype(np.float32))
    summary={'config':cfg,'metrics':metrics,'train_n':len(train_set),'test_n':len(test_set),
             'trainable_parameters':sum(x.numel() for x in model.parameters() if x.requires_grad),
             'peak_allocated_mib':torch.cuda.max_memory_allocated()/2**20,'elapsed_seconds_this_invocation':time.time()-started,'history':history,
             'attention_note':'View slots have already mixed information via self-attention; not isolated source attribution.'}
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print('DONE',args.dataset,args.mode,json.dumps(metrics),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--dataset',choices=base.SETS,required=True)
    parser.add_argument('--mode',choices=MODES,required=True);parser.add_argument('--epochs',type=int,default=100)
    parser.add_argument('--seed',type=int,default=20251);train(parser.parse_args())
