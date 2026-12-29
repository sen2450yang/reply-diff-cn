"""Re-run the 20 synthetic shop queries without sending text to a remote model."""
from pathlib import Path
import argparse, csv, hashlib, json, time
import torch, transformers
from transformers import AutoModelForCausalLM, AutoTokenizer
HERE=Path(__file__).resolve().parent

def fingerprint(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1048576), b""):
            h.update(part)
    return h.hexdigest()

def run(model_path, dest, seed, suite, policy):
    if dest.exists():
        raise FileExistsError(dest)
    cases = list(csv.DictReader((HERE/suite).read_text(encoding='utf8').splitlines(), delimiter='\t'))
    assert len({r['id'] for r in cases}) == len(cases)==20
    prompt=(HERE/policy).read_text(encoding='utf8').strip()
    if not torch.cuda.is_available() or torch.cuda.mem_get_info()[0] < 12*1024**3:
        raise RuntimeError("Please free 12 GiB of GPU memory first.")
    torch.set_num_threads(3)
    weights=[fingerprint(f) for f in sorted(model_path.glob('model*.safetensors'))]
    expected=['75311d91bb08cf0b882913da464a1e722a31fb44db35208663487efb7a3d8ed6','0b48adbb1f60e901153d91907ba11ce63bd4b8b584482e730f48808d055dfba1','7dd39ccca5e4de123c74c14af44c9bf2eb75df33b4614382af0134528e060d5d']
    if weights!=expected:
        raise ValueError("The release sample uses Qwen3-4B-Instruct-2507. Supply its three original shards.")
    tk=AutoTokenizer.from_pretrained(model_path,local_files_only=True,trust_remote_code=False,padding_side="left")
    model=AutoModelForCausalLM.from_pretrained(model_path,local_files_only=True,trust_remote_code=False,
         use_safetensors=True,dtype=torch.bfloat16).eval().to("cuda")
    options=dict(max_new_tokens=128,do_sample=True,top_k=20,top_p=.9, repetition_penalty=1.0,pad_token_id=tk.pad_token_id)
    result=dict(model="Qwen/Qwen3-4B-Instruct-2507",weights=weights,transformers=transformers.__version__,
        torch=torch.__version__,device="cuda",dtype="bfloat16",options=options,batch=5,seed=seed,
        inputs={name:fingerprint(HERE/name) for name in [policy,suite,"replay.py"]},samples=[])
    with torch.inference_mode():
        for temp in [.2,.5,.8]:
            torch.manual_seed(seed)
            stamp=time.perf_counter()
            for i in range(0,len(cases),5):
                batch=cases[i:i+5]
                messages=[tk.apply_chat_template([{"role":"system","content":prompt},{"role":"user","content":r["text"]}],
                          tokenize=False, add_generation_prompt=True) for r in batch]
                enc=tk(messages,add_special_tokens=False, padding=True,return_tensors="pt").to("cuda")
                outputs=model.generate(**enc,temperature=temp,**options)[:,enc.input_ids.shape[1]:]
                for row,out in zip(batch,outputs):
                    text=tk.decode(out,skip_special_tokens=True).strip()
                    result["samples"].append(dict(id=row['id'],temperature=temp,reply=text,eos=tk.eos_token_id in out.tolist()))
            print(temp,round(time.perf_counter()-stamp,1),"s",flush=True)
    with dest.open("x",encoding="utf8") as fp:
        json.dump(result,fp,ensure_ascii=False,indent=2)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument("model",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--seed",type=int,default=1229)
    ap.add_argument("--suite",choices=["scenarios.tsv","new.tsv"],default="scenarios.tsv")
    ap.add_argument("--policy",choices=["policy.txt","revised.txt"],default="policy.txt")
    args=ap.parse_args()
    run(args.model,args.output,args.seed,args.suite,args.policy)
