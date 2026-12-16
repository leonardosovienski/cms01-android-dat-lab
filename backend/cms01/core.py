"""CMS-01 Core 0.1, independente de fabricante. Somente teste de bancada."""
import base64, hashlib, json, os, time
from datetime import datetime, timezone
from uuid import uuid4
from threading import Lock, BoundedSemaphore
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from urllib import request

class InputError(Exception): pass
class BusyError(Exception): pass

class EchoVision:
    """Simulação: confirma transporte, não entende nem resolve imagens."""
    def __call__(self, image, mime, operation_id, timeout):
        return {"status":"ABSTAIN", "answer":"Imagem recebida: "+hashlib.sha256(image).hexdigest()[:12],
                "explanation":"Teste de transporte. Nenhuma questão interpretada.","warning":"SIMULADO"}

class OpenAIVision:
    """Responses API opcional, uso explícito de credenciais e modelo."""
    def __init__(self, key, model):
        if not key or not model: raise ValueError("Defina OPENAI_API_KEY e OPENAI_MODEL")
        self.key,self.model=key,model
    def __call__(self,image,mime,operation_id,timeout):
        url="data:"+mime+";base64,"+base64.b64encode(image).decode()
        instruction=("Em um simulado educacional autorizado, interprete esta foto. "
          "Se estiver incompleta, borrada ou sem alternativas, peça outra foto. "
          "Responda APENAS JSON: status = ANSWER, RECAPTURE ou ABSTAIN; "
          "answer, explanation e warning em português. Não invente dados invisíveis.")
        body={"model":self.model,"store":False,"input":[{"role":"user","content":[
             {"type":"input_text","text":instruction},{"type":"input_image","image_url":url,"detail":"high"}]}]}
        req=request.Request("https://api.openai.com/v1/responses",data=json.dumps(body).encode(),
              headers={"Content-Type":"application/json","Authorization":"Bearer "+self.key},method="POST")
        with request.urlopen(req,timeout=timeout) as response:
            obj=json.load(response)
        raw="".join(c.get('text','') for m in obj.get('output',[]) for c in m.get('content',[]) if c.get('type')=='output_text').strip()
        if raw.startswith('```'): raw=raw.split('\n',1)[-1].rsplit('```',1)[0].strip()
        try: return json.loads(raw)
        except (TypeError,ValueError):return {"status":"ABSTAIN","answer":"","explanation":"Saída não estruturada", "warning":"MODEL_OUTPUT_INVALID"}

class Core:
    VALID_MIME={'image/png':b'\x89PNG\r\n\x1a\n','image/jpeg':b'\xff\xd8','image/webp':b'RIFF'}
    VALID_SOURCE={'simulator','phone','rokid','meta','diy'}
    def __init__(self,provider,workers=4):
        self.provider=provider;self.lock=Lock();self.active={};self.states={}
        self.executor=ThreadPoolExecutor(max_workers=workers);self.capacity=BoundedSemaphore(workers)
    def close(self):self.executor.shutdown(wait=False,cancel_futures=True)
    def state(self,session):
        with self.lock:return self.states.get(session,'IDLE')
    def analyze(self,session,image,mime,source='simulator',timeout=20):
        if not session or len(session)>80 or any(not(c.isalnum() or c in '-_') for c in session):raise InputError('SESSION_INVALID')
        if source not in self.VALID_SOURCE:raise InputError('SOURCE_INVALID')
        if not .01<=timeout<=90:raise InputError('TIMEOUT_INVALID')
        if mime not in self.VALID_MIME:raise InputError('MIME_INVALID')
        if not image or len(image)>8*1024*1024 or not image.startswith(self.VALID_MIME[mime]):raise InputError('IMAGE_INVALID')
        if mime=='image/webp' and image[8:12]!=b'WEBP':raise InputError('IMAGE_INVALID')
        if not self.capacity.acquire(blocking=False):raise BusyError('CAPACITY_EXHAUSTED')
        with self.lock:
            if session in self.active:
                self.capacity.release();raise BusyError('SESSION_BUSY')
            oid=str(uuid4());self.active[session]=oid;self.states[session]='CAPTURING'
        result={'operation_id':oid,'session_id':session,'source':source,'image_sha256':hashlib.sha256(image).hexdigest(),
            'mime_type':mime,'timestamp':datetime.now(timezone.utc).isoformat(), 'state':'CAPTURING',
            'status':'','answer':'','explanation':'','warning':'','error_code':'','elapsed_ms':0}
        start=time.monotonic();submitted=False
        try:
            with self.lock:self.states[session]='PROCESSING'
            result['state']='PROCESSING'
            fut=self.executor.submit(self.provider,image,mime,oid,timeout)
            submitted=True
            fut.add_done_callback(lambda f:self.capacity.release())
            try:
                p=fut.result(timeout=timeout)
                if not isinstance(p,dict):raise ValueError('INVALID_PROVIDER_OUTPUT')
                status=p.get('status','ABSTAIN')
                if status not in ('ANSWER','RECAPTURE','ABSTAIN'):status='ABSTAIN'
                ans=p.get('answer','');expl=p.get('explanation','');warn=p.get('warning','')
                if not all(isinstance(x,str) for x in (ans,expl,warn)):raise ValueError('INVALID_PROVIDER_OUTPUT')
                if status=='RECAPTURE':ans=''
                if status=='ANSWER' and not ans.strip():status='ABSTAIN'
                with self.lock:
                    if self.active.get(session)!=oid:raise RuntimeError('CORRELATION_MISMATCH')
                    self.states[session]='DISPLAYING'
                result.update(state='DISPLAYING',status=status,answer=ans[:1200],explanation=expl[:1600],warning=warn[:600])
            except TimeoutError:
                result.update(state='TIMEOUT',status='ABSTAIN',error_code='PROVIDER_TIMEOUT',warning='Resultado tardio descartado')
            except Exception as e:
                result.update(state='ERROR',status='ABSTAIN',error_code='PROVIDER_OR_OUTPUT_ERROR',warning=type(e).__name__)
        finally:
            if not submitted:self.capacity.release()
            with self.lock:self.active.pop(session,None);self.states[session]='READY'
            result['elapsed_ms']=round((time.monotonic()-start)*1000)
        return result
