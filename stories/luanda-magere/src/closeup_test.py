import sys
from PIL import Image, ImageFilter
from kit import *
from cast import *
import sets as SETS
bg = SETS.flat("battle").filter(ImageFilter.GaussianBlur(9))
svg = Svg(1080, 1920)
luanda_bust(svg, 560, 820, 430, ex("fierce", look=(0.15, 0)), turn=0.15, stone=0.3)
fg = svg.raster(1.0)
bg.alpha_composite(fg); bg.convert("RGB").save(sys.argv[1])
