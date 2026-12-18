'use strict';
const { V, T, orders } = window.input,
  txMap = new Map(),
  geoMap = new Map();
const bytes = (b) => Uint8Array.from(atob(b), (ch) => ch.charCodeAt(0));
const cv = document.getElementById('view'),
  gl = cv.getContext('webgl2', { alpha: true, antialias: false, preserveDrawingBuffer: true }),
  ext = gl.getExtension('WEBGL_compressed_texture_s3tc');
function tex(id) {
  if (txMap.has(id)) return txMap.get(id);
  const t = gl.createTexture(),
    t2 = gl.TEXTURE_2D;
  gl.bindTexture(t2, t);
  let a = bytes(T[id]),
    head = new Uint32Array(a.buffer, 0, 32),
    fmt = String.fromCharCode(...a.slice(84, 88)),
    h = head[3],
    w = head[4],
    q = 128,
    n = head[7] || 1;
  if (fmt.startsWith('DXT') && ext) {
    let f = ext['COMPRESSED_RGBA_S3TC_' + fmt + '_EXT'];
    for (let z = 0; z < n; z++) {
      let len = Math.ceil(w / 4) * Math.ceil(h / 4) * (fmt === 'DXT1' ? 8 : 16);
      gl.compressedTexImage2D(t2, z, f, w, h, 0, a.subarray(q, q + len));
      q += len;
      w = Math.max(w >> 1, 1);
      h = Math.max(h >> 1, 1);
    }
    gl.texParameteri(t2, gl.TEXTURE_MAX_LEVEL, n - 1);
  } else if (head[22] === 24 || head[22] === 32) {
    let b = new Uint8Array(w * h * 4);
    for (let i = 0; i < b.length; i += 4, q += head[22] / 8) {
      b[i] = a[q + 2];
      b[i + 1] = a[q + 1];
      b[i + 2] = a[q];
      b[i + 3] = 255;
    }
    gl.texImage2D(t2, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, b);
    gl.generateMipmap(t2);
  } else throw Error('DDS ' + id + ' ' + fmt);
  gl.texParameteri(t2, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(t2, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  let err = gl.getError();
  if (err) throw Error('texture ' + id + ' gl ' + err);
  txMap.set(id, t);
  return t;
}
function shader(type, txt) {
  const s = gl.createShader(type);
  gl.shaderSource(s, '#version 300 es\nprecision highp float;\n' + txt);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
  return s;
}
let prg = gl.createProgram();
gl.attachShader(
  prg,
  shader(
    gl.VERTEX_SHADER,
    `
layout(location=0)in vec3 a;
layout(location=2)in vec2 coords;
out vec3 P;
out vec2 uv;
void main(){
 P=a;uv=vec2(coords.x,1.-coords.y);
 gl_Position=vec4(uv*2.-1.,0.,1.);
}`
  )
);
gl.attachShader(
  prg,
  shader(
    gl.FRAGMENT_SHADER,
    `
in vec3 P;
in vec2 uv;
uniform sampler2D diffuse,smap,crest;
uniform float bakeSpec,part,version,polish;
uniform vec3 metal,accent,line;
out vec4 frag;
float band(float x,float a,float b){return smoothstep(a-.012,a+.012,x)*(1.-smoothstep(b-.012,b+.012,x));}
void main(){
 vec4 px=texture(diffuse,uv);
 vec3 D=px.rgb, S=texture(smap,uv).rgb;
 vec3 shine=vec3(0.);
 bool hand=part==2.,boot=part==3.;
 if(boot||hand){
   float z=P.z;
   float ht=clamp((z-.80)/.15,0.,1.);
   float xh=abs(abs(P.x)-(.327-.011*ht));
   float bx=abs(P.x)-(.18-.073*z);
   float x=hand?xh/.059:abs(bx)/(.064+.052*max(z-.14,0.));
   float h=hand?ht:clamp((z-.088)/.404,0.,1.);
   float face=hand?1.:smoothstep(-.048,-.018,P.y+sign(P.x)*.04*(.95-z)+.1*z);
   float edge=h-.235*x;
   float foot=boot?1.-smoothstep(.083,.145,z):0.;
   float fill=0.,trim=0.;
   if(version<.5){
     fill=band(h,.78,1.04)+band(h,.10,.155)*.83;
     trim=band(h,.744,.76)+band(h,.165,.18);
   }else if(version<1.5){
     float width=hand?.61:.39+.29*h;
     fill=(1.-smoothstep(width-.015,width+.02,x))*band(h,.115,1.05)*face;
     trim=(band(x,width+.012,width+.06)*band(h,.1,1.04)+band(h,.086,.11)*step(x,width+.05))*face;
     fill+=foot*band(x,.32,.43)*.9;
   }else{
     fill=(band(edge,.09,.22)*.95+band(edge,.25,.29)*.82+band(edge,.68,.89)*.9)*face;
     trim=(band(edge,.22,.24)+band(edge,.72,.75)+band(edge,.075,.09))*face;
     vec2 mark=vec2(.5+(hand?((abs(P.x)-.313)/.069):bx/.090),.5+((hand?.51:.572)-h)*(hand?2.46:3.85));
     float sig=texture(crest,mark).a*step(0.,min(mark.x,mark.y))*step(max(mark.x,mark.y),1.)*face;
     trim+=sig*1.4;
     fill+=foot*band(x,.30,.55)*.65;
   }
   float lum=dot(D,vec3(.26,.62,.12));
   float relief=clamp(pow(lum/(hand?.394:.289),.76),.26,1.56);
   vec3 m=mix(metal,accent,clamp(fill,0.,1.));
   D=mix(m,line,clamp(trim,0.,1.))*relief;
   shine=vec3(polish*min(1.35,dot(S,vec3(.67,1.15,.50)))*mix(.95,.48,clamp(fill,0.,1.)));
 }
 frag=vec4(clamp(bakeSpec>.5?shine/(polish*1.4):D,0.,1.),1.);
}`
  )
);
gl.linkProgram(prg);
if (!gl.getProgramParameter(prg, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(prg));
gl.useProgram(prg);
const loc = (k) => gl.getUniformLocation(prg, k),
  f = (k, v) => gl.uniform1f(loc(k), v),
  rgb = (k, v) => gl.uniform3fv(loc(k), v);
gl.uniform1i(loc('diffuse'), 0);
gl.uniform1i(loc('smap'), 2);
function geometry(i, j) {
  let key = i + '-' + j;
  if (geoMap.has(key)) return geoMap.get(key);
  let o = V[i][j],
    vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, bytes(o.v), gl.STATIC_DRAW);
  for (let a = 0; a <= 2; a += 2) {
    gl.enableVertexAttribArray(a);
    gl.vertexAttribPointer(a, a === 0 ? 3 : 2, gl.FLOAT, false, 20, a === 0 ? 0 : 12);
  }
  let tri = bytes(o.tri);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, tri, gl.STATIC_DRAW);
  let result = { vao, len: tri.length / 4 };
  geoMap.set(key, result);
  return result;
}
// Render the approved masks directly in mesh UV space. The first triangle
// wins overlapping islands, matching the local review renderer.
function draw(j, i, spec) {
  const { colors, polish, version } = orders[j];
  insignia(j);
  gl.viewport(0, 0, cv.width, cv.height);
  gl.enable(gl.DEPTH_TEST);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  f('version', 'ABC'.indexOf(version));
  f('bakeSpec', spec);
  f('polish', polish);
  f('part', i === 725 ? 2 : 3);
  colors.forEach((color, k) =>
    rgb(
      ['metal', 'accent', 'line'][k],
      color.map((x) => x / 255)
    )
  );
  for (const k of [0, 2]) {
    gl.activeTexture(gl.TEXTURE0 + k);
    gl.bindTexture(gl.TEXTURE_2D, tex(i + '_' + k));
  }
  V[i].forEach((_, index) => {
    const { vao, len } = geometry(i, index);
    gl.bindVertexArray(vao);
    gl.drawElements(gl.TRIANGLES, len, gl.UNSIGNED_INT, 0);
  });
}

// Original line symbols for the proposed engraved strips. Mirror in U.
const marks = [
  'M50 91 L43 68 29 81 37 56 16 64 27 46 11 32 7 8 29 25 43 42 49 30 42 22 50 13 58 22 51 30 57 42 71 25 93 8 89 32 73 46 84 64 63 56 71 81 57 68Z M23 29L36 43M77 29L64 43',
  'M50 91 L17 58 10 16 28 38 36 28 30 10 50 24 70 10 64 28 72 38 90 16 83 58Z M24 48L42 53 50 70 58 53 76 48 M40 69L50 82 60 69',
  'M50 90 L18 64 9 37 20 15 42 23 50 12 58 23 80 15 91 37 82 64Z M20 15L30 45 45 50 47 60 36 71 50 67 64 71 53 60 55 50 70 45 80 15 M50 24V42',
  'M50 8L72 15 86 33 86 55 72 86 64 52 76 44 60 44 53 69 47 69 40 44 24 44 36 52 28 86 14 55 14 33 28 15Z M50 8V31 M22 30H78',
  'M73 17A36 36 0 1 0 73 83 A30 30 0 0 1 73 17 Z M64 27L69 45 86 50 69 55 64 73 59 55 42 50 59 45Z',
  'M50 92L37 49 12 30 9 10 39 28 50 8 61 28 91 10 88 30 63 49Z M50 25V76 M22 47L35 62 38 76 M78 47L65 62 62 76',
  'M16 9L48 35 59 17 72 24 90 31 70 41 72 61 84 82 53 70 37 87 26 79 41 59 16 49 8 26 30 37Z M57 31L64 28M36 48L50 58',
  'M9 15L43 34 50 48 57 34 91 15 83 41 68 50 72 61 58 60 50 89 42 60 28 61 32 50 17 41Z M9 15L34 42M91 15L66 42',
  'M50 9L60 37 50 81 40 37Z M49 91L13 28 32 38 27 56 37 82M51 91L87 28 68 38 73 56 63 82',
  'M37 9H63L56 38 89 32V56L56 50 63 90H37L44 50 11 56V32L44 38Z M50 21V72 M23 44H77',
  'M9 32L26 23 38 44Q55 68 74 36L67 29 82 16 92 35 83 42Q47 107 9 32Z M24 38L34 29 M57 61L63 73',
  'M50 21V7 M71 30L81 18 M79 47L93 45 M29 30L19 18 M21 47L7 45 M17 64H83 M27 63A23 23 0 0 1 73 63 M29 75H71 M43 86H57',
  'M38 89L32 67 13 39 22 34 32 43 32 19 42 16 45 37 45 12 56 12 57 36 60 17 70 20 69 40 74 28 83 33 77 62 67 71 69 89Z M32 67L68 71 M31 45L44 50 52 59',
  'M50 10L84 25 78 65 50 90 22 65 16 25Z M50 10V90 M16 25L50 48 84 25 M22 65L50 48 78 65',
  'M50 90V11 M27 37L50 11 73 37 50 30Z M19 48L50 71 81 48 M25 65L50 84 75 65',
  'M45 12Q8 44 33 72L49 88 38 61 50 43 62 61 51 88 67 72Q92 44 55 12L62 39 50 29 38 39Z',
  'M12 8L37 28 50 23 63 28 88 8 82 49 68 68 57 87H43L32 68 18 49Z M21 41L40 50 46 68H54L60 50 79 41 M46 73L50 80 54 73',
  'M38 43Q9 35 18 12L33 26 43 17 38 43 50 57 62 43 57 17 67 26 82 12Q91 35 62 43 M50 57Q74 69 51 84Q18 84 30 59L38 67 M24 48L43 56 M76 48L57 56 M40 61H60',
  'M50 71Q9 14 50 9Q91 14 50 71Z M30 38L46 51 M70 38L54 51 M38 58Q5 25 12 69L22 55Q22 91 45 71 M62 58Q95 25 88 69L78 55Q78 91 55 71 M50 71V92',
];
const sigTex = gl.createTexture();
function insignia(i) {
  const s = document.createElement('canvas');
  s.width = s.height = 256;
  let ctx = s.getContext('2d');
  ctx.scale(2.56, 2.56);
  ctx.strokeStyle = 'white';
  ctx.lineWidth = 4.8;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.stroke(new Path2D(marks[i]));
  gl.activeTexture(gl.TEXTURE3);
  gl.bindTexture(gl.TEXTURE_2D, sigTex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, s);
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.uniform1i(loc('crest'), 3);
  gl.activeTexture(gl.TEXTURE0);
}
