pass
import argparse,json,os,time
from pathlib import Path
import numpy as np
import torch
from PIL import Image
import run_chronos_siglip as base

ROOT=Path(__file__).resolve().parent
OUT=Path(os.environ.get('RUL_DUALVIEW_OUTPUT',str(ROOT/'results'/'dualview_offline'))).resolve()
base.OUT=OUT
_original_cache=base.cache

def aux_image(x):
    t,c=x.shape
    if t==30:

        mean=x.mean(axis=0,keepdims=True);std=x.std(axis=0,keepdims=True)
        v=np.clip((x-mean)/np.maximum(std,1e-8),-3,3).T
        pixels=np.rint((v+3)*(255/6)).astype(np.uint8)
        return Image.fromarray(pixels,'L').resize((224,224),Image.Resampling.NEAREST).convert('RGB')
    if t!=1024:raise ValueError(f'Unsupported window length {t}')



    panels=[];window=np.hanning(128).astype(np.float32)
    for j in range(c):
        frames=np.stack([x[k:k+128,j] for k in range(0,t-128+1,32)])
        power=np.abs(np.fft.rfft(frames*window,axis=1))**2
        a=np.log1p(power).T[::-1];lo=float(a.min());hi=float(a.max())
        pixels=np.rint(255*(a-lo)/max(hi-lo,1e-8)).astype(np.uint8)
        panels.append(Image.fromarray(pixels,'L').resize((224,224//c),Image.Resampling.BILINEAR))
    result=Image.new('L',(224,224),0)
    for j,panel in enumerate(panels):result.paste(panel,(0,j*(224//c)))
    return result.convert('RGB')

def visual_two(ds,part):
    wave_path=_original_cache(ds,part,'visual');p=base.source(ds);src=p/(part+'_data.npy');x=np.load(src,mmap_mode='r');n,t,c=x.shape
    folder=OUT/'cache'/ds;target=folder/(part+'_two_view_mean.npy');manifest=folder/(part+'_two_view_mean.json');partpath=folder/(part+'_two_view_mean.partial.npy');progress=folder/(part+'_two_view_mean.progress');partialmeta=folder/(part+'_two_view_mean.partial.json')
    sig={'version':1,'data_sha256':base.sha(src),'weight_sha256':base.sha(base.VISION/'model.safetensors'),'processor_sha256':base.sha(base.VISION/'preprocessor_config.json'),'implementation_sha256':base.sha(Path(__file__)),'base_implementation_sha256':base.sha(Path(base.__file__)),'shape':[n,768],'views':['wave','channel_time_heatmap' if t==30 else 'stft_128_hop32_logpower'],'fusion':'arithmetic mean of frozen pooled outputs','dtype':'float16'}
    if manifest.exists():
        if json.loads(manifest.read_text(encoding='utf8'))!=sig:raise RuntimeError('Two-view cache manifest mismatch')
        a=np.load(target,mmap_mode='r');assert a.shape==(n,768);return target
    if partpath.exists() and progress.exists() and partialmeta.exists() and json.loads(partialmeta.read_text(encoding='utf8'))==sig:
        start=int(progress.read_text());buf=np.lib.format.open_memmap(partpath,mode='r+')
    else:
        start=0;buf=np.lib.format.open_memmap(partpath,mode='w+',dtype=np.float16,shape=(n,768));partialmeta.write_text(json.dumps(sig),encoding='utf8');progress.write_text('0')
    from transformers import AutoImageProcessor,SiglipVisionModel
    processor=AutoImageProcessor.from_pretrained(str(base.VISION),local_files_only=True,use_fast=False);model=SiglipVisionModel.from_pretrained(str(base.VISION),local_files_only=True).cuda().eval();wv=np.load(wave_path,mmap_mode='r');begin=time.perf_counter();batch=32
    for i in range(start,n,batch):
        v=np.array(x[i:i+batch],dtype=np.float32);assert np.isfinite(v).all();images=[aux_image(a) for a in v];inputs=processor(images=images,return_tensors='pt')['pixel_values'].cuda()
        with torch.inference_mode(): other=model(pixel_values=inputs).pooler_output.cpu().numpy()
        z=(np.asarray(wv[i:i+len(v)],dtype=np.float32)+other)/2;assert np.isfinite(z).all();buf[i:i+len(v)]=z.astype(np.float16);buf.flush();progress.write_text(str(i+len(v)))
        if i==start or i//batch%100==0:print('CACHE_DUALVIEW',ds,part,i+len(v),'/',n,flush=True)
    del buf,model;torch.cuda.empty_cache();os.replace(partpath,target);manifest.write_text(json.dumps(sig,indent=2),encoding='utf8');partialmeta.unlink(missing_ok=True);progress.unlink(missing_ok=True);(folder/(part+'_two_view_seconds.txt')).write_text(str(time.perf_counter()-begin));return target

def wrapper(ds,part,kind):return visual_two(ds,part) if kind=='visual' else _original_cache(ds,part,kind)
base.cache=wrapper
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',choices=base.SETS,required=True);p.add_argument('--epochs',type=int,default=100);p.add_argument('--seed',type=int,default=20251);a=p.parse_args();a.mode='concat';base.run(a)
