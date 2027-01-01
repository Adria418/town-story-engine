import sherpa_onnx,numpy as np,subprocess,re,difflib,sys
d='/dev/shm/asr/sherpa-onnx-whisper-base.en/base.en-'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
C='/home/user/cocajolaoffical/town-story-engine/bounce/clips/walking/';n=lambda s:re.findall(r"[a-z']+",s.lower());w=n(open(C+'script.txt').read())
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32);v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',(sys.argv[2] if len(sys.argv)>2 else C+'audio/vo.wav'),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32);o=[];i=0
while i<len(a):                     # cut only where the voice itself is quiet
    j=min(len(a),i+16000*9)
    if j<len(a): e=[np.abs(v[k:k+1600]).mean() for k in range(j-64000,j,800)];j=j-64000+int(np.argmin(e))*800+800
    s=r.create_stream();s.accept_waveform(16000,np.concatenate([np.zeros(4000,np.float32),a[i:j],np.zeros(4000,np.float32)]));r.decode_stream(s);o.append(s.result.text);i=j
g=n(' '.join(o));m=difflib.SequenceMatcher(None,w,g);print(round(m.ratio(),3),[(w[a:b],g[c:e]) for t,a,b,c,e in m.get_opcodes() if t!='equal'])
