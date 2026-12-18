"""Recreate the final terrain and armor edits from the local 14-material FX input."""
from pathlib import Path
import hashlib
import sys

if not __debug__:
    raise RuntimeError("Run without -O")

src, out = map(Path, sys.argv[1:])
sha = lambda data: hashlib.sha256(data).hexdigest()
header = (src/'fx_configuration.h').read_bytes()
assert sha(header) == '8eeea2b633fe6717edeb01079d4c7296b163e56df17e7045186d28312c414eb7'
s = (src/'mbsrc.fx').read_bytes()
assert sha(s)=='2c164e9d6bfd764c7206fbb9b3a15fd45dce6f2336d1f71484f45beb3ae4718a'
s=s.decode('latin1').replace('\r\n','\n')
old=s[s.index('float3 measure = lerp(',s.index('float4 rtcGroundProbe')):]
old=old[:old.index('\n    }')]
assert s.count(old)==3
s=s.replace(old,"""float4 f = saturate((h + 15.0f) * 0.1f - float4(0,1,2,3));
        float3 ramp = (float3(68,109,163) + f.x*float3(34,44,-5) + f.y*float3(44,5,-40) + f.z*float3(49,-1,-34) + f.w*float3(20,-37,-36)) / 255.0f;
        float tint = step(1.5f, rtcGroundProbe.x) * saturate(rtcGroundProbe.w);
        float lineAmount = step(0.5f, abs(rtcGroundProbe.x-2.0f)) * band * 0.68f;
        Output.RGBColor.rgb = lerp(lerp(Output.RGBColor.rgb, ramp, tint),float3(.12f,.12f,.15f),lineAmount);""")
oldBand='float band = (1.0f-smoothstep(w, 1.65f*w, d)) * saturate(w * 800.0f);'
assert s.count(oldBand)==3
s=s.replace(oldBand,"""float major = 1.0f - step(.25f,frac(floor(h / pitch + .5f) * .5f));
        float grad = max(.0001f, fwidth(h));
        float widthPx = .72f + .26f*major;
        float band = (1.0f - smoothstep(widthPx*w, (widthPx+.61f)*w, d))
                   * saturate(grad*800.0f - .08f) * (1.0f-smoothstep(.17f, .42f, grad/(pitch*(1.0f+major))));""")
s=s.replace("Output.RGBColor.rgb = lerp(lerp(Output.RGBColor.rgb, ramp, tint),float3(.12f,.12f,.15f),lineAmount);","""float3 filled = lerp(Output.RGBColor.rgb, ramp, tint);
        float lum = dot(filled,float3(.2126f,.7152f,.0722f));
        float3 ink = lerp(float3(.72f,.67f,.50f),float3(.043f,.042f,.037f),step(.15f,lum));
        Output.RGBColor.rgb = lerp(filled,ink,lineAmount);""")
s = s.replace('\n','\r\n').encode('latin1')
assert hashlib.sha256(s).hexdigest()=='f91c26ab3ac4aa9e33503d706f4370e4ed5ae14e89b7e06e324b191ba32457d7'
target=b'Out.PointLightSpecular.xyz = calculate_point_lights_specular(vWorldPos, vWorldN, viewdir, true).rgb;'
assert s.count(target)==2
assert s.index(b'VS_OUTPUT_STANDART vs_main_standart (') < s.index(target) < s.index(b'VS_OUTPUT_STANDART vs_main_standart_Instanced (')
# Earlier forward pass for skinned bump materials in unshadowed light.
extra=b"""
float3 rtc_armor_gloss(float3 pos, float3 n, float3 eye)
{
    float3 result = 0;
    for(int k=0; k<iLightPointCount; ++k) {
        float3 l = vLightPosDir[k].xyz-pos;
        float d2 = max(dot(l,l),0.0001f);
        float3 halfDir = normalize(eye + l*rsqrt(d2));
        result += vLightDiffuse[k].rgb * (pow(saturate(dot(halfDir,n)),fMaterialPower)/d2);
    }
    return result;
}
""".replace(b'\n',b'\r\n')
i=s.index(b'VS_OUTPUT_STANDART vs_main_standart (')
s=s[:i]+extra+s[i:]
s=s.replace(target,b'if(use_skinning && PcfMode == PCF_NONE) Out.PointLightSpecular.xyz = rtc_armor_gloss(vWorldPos.xyz,vWorldN.xyz,viewdir); else '+target,1)

assert sha(s) == '1f69b9d7d13bffcc7fae6d5dac16e9c9ff6525e1b9702eabc77a7f0022f3299b'
out.mkdir()
(out/'mbsrc.fx').write_bytes(s)
(out/'fx_configuration.h').write_bytes(header)
