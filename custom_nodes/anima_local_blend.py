import torch
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

class LocalCrop:
    CATEGORY="image/inpaint"
    FUNCTION="run"
    RETURN_TYPES=("IMAGE","MASK","ANIMA_REGION")
    RETURN_NAMES=("crop","noise_mask","region")
    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"image":("IMAGE",),"mask":("MASK",),"context":("INT",{"default":192,"min":64,"max":1024}),"expand":("INT",{"default":16,"min":0,"max":64}),"feather":("INT",{"default":12,"min":1,"max":64})}}
    def run(self,image,mask,context,expand,feather):
        h,w=image.shape[1:3]
        m=mask[0].cpu().numpy().clip(0,1)
        y,x=np.where(m>0.01)
        if not len(x) or m.shape!=(h,w):
            raise ValueError("Load Image の Mask Editor で修正範囲を塗って保存してください。")
        def bounds(v,n):
            length=min(n,max(768,int(v.max()-v.min()+1)+2*context))
            start=max(0,min(n-length,(int(v.min()+v.max())+1-length)//2))
            return start,start+length
        a,b=bounds(x,w); c,d=bounds(y,h)
        m=m[c:d,a:b]
        inside=m>0.01
        dist=distance_transform_edt(inside) if not inside.all() else np.full(m.shape,feather)
        t=np.minimum(1,dist/min(feather,max(1,dist.max())))
        alpha=(m*t*t*(3-2*t)).astype('float32')
        noise=gaussian_filter((distance_transform_edt(~inside)<=expand).astype('float32'),max(1,expand/2))
        pads=((0,(c-d)%16),(0,(a-b)%16))
        crop=np.pad(image[0,c:d,a:b].cpu().numpy(),pads+((0,0),),mode='reflect')
        return torch.from_numpy(crop)[None],torch.from_numpy(np.pad(noise,pads,mode='edge'))[None],(image,a,b,c,d,torch.from_numpy(alpha))

class LocalBlend:
    CATEGORY="image/inpaint"
    FUNCTION="run"
    RETURN_TYPES=("IMAGE",)
    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"region":("ANIMA_REGION",),"decoded":("IMAGE",)}}
    def run(self,region,decoded):
        image,a,b,c,d,alpha=region
        result=image.expand(len(decoded),-1,-1,-1).clone()
        target=result[:,c:d,a:b]
        target.lerp_(decoded[:,:d-c,:b-a].to(target),alpha[...,None].to(target))
        return (result,)

NODE_CLASS_MAPPINGS={"AnimaLocalCrop":LocalCrop,"AnimaLocalBlend":LocalBlend}
