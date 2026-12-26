from PIL import Image, ImageFilter
import sys
B='C:/tmp/food/_work/catalog/cutouts/'; O=sys.argv[1]
# 要蓋掉的小字區塊（原圖像素）
R={'meijing':[(232,303,465,342),(188,126,222,252),(98,146,120,262)],
 'cuimei':[(33,383,118,428),(12,555,118,662),(418,385,472,645),(140,646,370,668),(296,390,392,418)],
 'zisumei':[(6,246,48,296),(186,168,226,300),(56,292,170,305),(132,166,182,184)],
 'meijiang':[(266,306,292,442),(104,470,126,542),(156,656,310,704),(22,626,124,660),(158,568,268,602),(26,546,72,562)]}
for k,bs in R.items():
    im=Image.open(B+k+'.webp').convert('RGBA'); a=im.split()[3]; out=im.copy()
    for b in bs:
        p=im.crop(b); w,h=p.size
        # 先縮到很小再放大，等於只留底色漸層
        from PIL import ImageOps
        q=p.convert('RGB').filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(9))
        m=Image.new('L',(w,h),0); m.paste(255,(3,3,w-3,h-3)); m=m.filter(ImageFilter.GaussianBlur(2))
        out.paste(q,b[:2],m)
    out.putalpha(a); out.save(f'{O}/{k}.png')
